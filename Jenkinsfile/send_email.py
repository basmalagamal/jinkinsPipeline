
import smtplib
import os
import re
from html import escape
from email.message import EmailMessage

# Gmail configuration
sender = os.environ["GMAIL_USER"]
password = os.environ["GMAIL_APP_PASSWORD"]
receiver = os.environ["EMAIL_RECEIVER"]

# Jenkins build information
job_name = os.environ.get("JOB_NAME", "Jenkins Pipeline")
build_number = os.environ.get("BUILD_NUMBER", "N/A")
build_url = os.environ.get("BUILD_URL", "")
status = os.environ.get("BUILD_RESULT", "FAILURE")

# Read Jenkins console log
jenkins_home = os.environ.get("JENKINS_HOME", "/var/jenkins_home")

log_path = os.path.join(
    jenkins_home,
    "jobs",
    job_name,
    "builds",
    build_number,
    "log"
)

try:
    with open(log_path, "r", encoding="utf-8", errors="replace") as file:
        console_lines = file.readlines()

    console_output = "".join(console_lines[-60:])

except Exception as error:
    console_output = f"Could not read console log: {error}"

# Extract possible error messages
error_lines = [
    line.strip()
    for line in console_output.splitlines()
    if re.search(
        r"error|exception|failed|failure|exit code|aborted",
        line,
        re.IGNORECASE
    )
]

if error_lines:
    problem = "\n".join(error_lines[-8:])
else:
    problem = "The pipeline did not complete successfully. Check the console output below."

# Prepare email
msg = EmailMessage()

msg["Subject"] = f"[Jenkins] {status}: {job_name} - Build #{build_number}"
msg["From"] = sender
msg["To"] = receiver

# Plain text version
msg.set_content(f"""
JENKINS PIPELINE REPORT

Status: {status}
Project: {job_name}
Build Number: #{build_number}

PROBLEM DETAILS:
{problem}

CONSOLE OUTPUT:
{console_output}

BUILD URL:
{build_url}

Please review the build logs for further investigation.
""")

# HTML version
safe_job = escape(job_name)
safe_number = escape(build_number)
safe_status = escape(status)
safe_problem = escape(problem)
safe_console = escape(console_output)
safe_url = escape(build_url, quote=True)

if status == "ABORTED":
    status_color = "#d97706"
else:
    status_color = "#dc3545"

msg.add_alternative(f"""
<!DOCTYPE html>
<html>
<body style="margin:0; padding:30px; background:#f1f5f9;
             font-family:Arial,sans-serif; color:#1e293b;">

<div style="max-width:700px; margin:auto; background:white;
            border-radius:12px; overflow:hidden;">

    <div style="background:#1e293b; padding:25px; color:white;">
        <h2 style="margin:0;">Jenkins Pipeline Report</h2>
        <p style="color:#cbd5e1; margin-bottom:0;">
            Automated Build Notification
        </p>
    </div>

    <div style="padding:25px;">

        <div style="background:#fff1f2; padding:18px;
                    border-left:5px solid {status_color};
                    border-radius:5px;">

            <h2 style="color:{status_color}; margin:0;">
                BUILD {safe_status}
            </h2>

            <p style="margin-bottom:0;">
                Your pipeline did not complete successfully.
            </p>
        </div>

        <h3>Build Information</h3>

        <table style="width:100%; border-collapse:collapse;">
            <tr>
                <td style="padding:10px; border-bottom:1px solid #eee;">
                    Project
                </td>
                <td style="padding:10px; border-bottom:1px solid #eee;">
                    <b>{safe_job}</b>
                </td>
            </tr>

            <tr>
                <td style="padding:10px; border-bottom:1px solid #eee;">
                    Build Number
                </td>
                <td style="padding:10px; border-bottom:1px solid #eee;">
                    <b>#{safe_number}</b>
                </td>
            </tr>

            <tr>
                <td style="padding:10px; border-bottom:1px solid #eee;">
                    Status
                </td>
                <td style="padding:10px; border-bottom:1px solid #eee;
                           color:{status_color};">
                    <b>{safe_status}</b>
                </td>
            </tr>
        </table>

        <h3 style="margin-top:30px;">Problem Details</h3>

        <div style="background:#fff7ed; border:1px solid #fed7aa;
                    padding:15px; border-radius:6px;
                    white-space:pre-wrap; font-size:13px;">
{safe_problem}
        </div>

        <h3 style="margin-top:30px;">Console Output</h3>

        <p style="font-size:13px; color:#64748b;">
            Last 60 lines of the Jenkins build log:
        </p>

        <pre style="background:#111827; color:#e5e7eb;
                    padding:18px; border-radius:8px;
                    font-size:12px; white-space:pre-wrap;
                    overflow-wrap:anywhere;">{safe_console}</pre>

        <div style="text-align:center; margin:30px 0;">
            <a href="{safe_url}"
               style="background:#2563eb; color:white;
                      padding:14px 25px; text-decoration:none;
                      border-radius:6px; font-weight:bold;">
                Open Jenkins Build
            </a>
        </div>

    </div>

    <div style="background:#f8fafc; padding:18px;
                text-align:center; color:#94a3b8;
                font-size:12px;">
        Automated notification sent by Jenkins.
    </div>

</div>
</body>
</html>
""", subtype="html")

# Send email
with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(sender, password)
    server.send_message(msg)

print("Detailed Jenkins report sent successfully!")
