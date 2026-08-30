import os
import shutil
import subprocess
import tempfile
import uuid
from datetime import datetime

from app import db
from app.models import Deployment, Project


class DeploymentService:
    """Handles real Docker-based application deployments."""

    def __init__(self, deployment):
        self.deployment = deployment
        self.work_dir = None

    def _update(self, status=None, progress=None, logs=None):
        if status is not None:
            self.deployment.status = status

        if progress is not None:
            self.deployment.progress = progress

        if logs is not None:
            self.deployment.logs = logs

        db.session.commit()

    def _append_log(self, message):
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

        current = self.deployment.logs or ""

        current += f"[{timestamp}] {message}\n"

        self.deployment.logs = current
        db.session.commit()

    def _run_command(self, command, cwd=None, timeout=600):
        """Run a system command and return output."""

        process = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False
        )

        output = ""

        if process.stdout:
            output += process.stdout

        if process.stderr:
            output += process.stderr

        return process.returncode, output

    def _clone_repository(self, repository_url, branch):
        self.work_dir = tempfile.mkdtemp(
            prefix=f"clouddeploy_{self.deployment.id}_"
        )

        self._append_log(
            f"Cloning repository: {repository_url}"
        )

        command = [
            "git",
            "clone",
            "--depth",
            "1",
            "--branch",
            branch,
            repository_url,
            self.work_dir
        ]

        code, output = self._run_command(
            command,
            timeout=300
        )

        if output:
            self._append_log(output)

        if code != 0:
            raise RuntimeError(
                "Git repository cloning failed."
            )

        self._append_log(
            "Repository cloned successfully."
        )

    def _build_image(self, image_name, dockerfile_path):
        self._append_log(
            f"Building Docker image: {image_name}"
        )

        dockerfile = os.path.join(
            self.work_dir,
            dockerfile_path
        )

        if not os.path.isfile(dockerfile):
            raise FileNotFoundError(
                f"Dockerfile not found: {dockerfile_path}"
            )

        command = [
            "docker",
            "build",
            "-f",
            dockerfile,
            "-t",
            image_name,
            self.work_dir
        ]

        code, output = self._run_command(
            command,
            timeout=1200
        )

        if output:
            self._append_log(output)

        if code != 0:
            raise RuntimeError(
                "Docker image build failed."
            )

        self.deployment.image_name = image_name
        db.session.commit()

        self._append_log(
            "Docker image built successfully."
        )

    def _start_container(self, image_name):
        container_name = (
            f"clouddeploy-{self.deployment.id}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        self._append_log(
            f"Starting container: {container_name}"
        )

        command = [
            "docker",
            "run",
            "-d",
            "--name",
            container_name,
            image_name
        ]

        code, output = self._run_command(
            command,
            timeout=120
        )

        if output:
            self._append_log(output)

        if code != 0:
            raise RuntimeError(
                "Docker container failed to start."
            )

        container_id = output.strip().splitlines()[0]

        self.deployment.container_name = container_name
        self.deployment.container_id = container_id

        db.session.commit()

        self._append_log(
            f"Container started: {container_id[:12]}"
        )

    def _verify_container(self):
        self._append_log(
            "Checking container health..."
        )

        command = [
            "docker",
            "inspect",
            "-f",
            "{{.State.Running}}",
            self.deployment.container_id
        ]

        code, output = self._run_command(
            command,
            timeout=60
        )

        if code != 0:
            raise RuntimeError(
                "Unable to inspect Docker container."
            )

        running = output.strip().lower()

        if running != "true":
            logs_code, logs = self._run_command(
                [
                    "docker",
                    "logs",
                    self.deployment.container_id
                ],
                timeout=60
            )

            if logs:
                self._append_log(
                    "Container logs:\n" + logs
                )

            raise RuntimeError(
                "Container started but is not running."
            )

        self._append_log(
            "Container health check passed."
        )

    def cleanup(self):
        """Remove temporary source directory."""

        if self.work_dir and os.path.exists(
            self.work_dir
        ):
            shutil.rmtree(
                self.work_dir,
                ignore_errors=True
            )

        self.work_dir = None

    def deploy(self):
        """Execute a complete Docker deployment."""

        project = Project.query.get(
            self.deployment.project_id
        )

        if not project:
            raise ValueError(
                "Deployment project could not be found."
            )

        self.deployment.status = "Running"
        self.deployment.progress = 5
        self.deployment.started_at = datetime.utcnow()

        db.session.commit()

        try:
            if not project.repository_url:
                raise ValueError(
                    "Project does not have a repository URL."
                )

            branch = project.branch or "main"

            dockerfile_path = (
                project.dockerfile_path
                or "Dockerfile"
            )

            self._append_log(
                "Starting deployment..."
            )

            self.deployment.progress = 10
            db.session.commit()

            self._clone_repository(
                project.repository_url,
                branch
            )

            self.deployment.progress = 30
            db.session.commit()

            image_name = (
                f"clouddeploy/project-"
                f"{project.id}:deployment-"
                f"{self.deployment.id}"
            )

            self._build_image(
                image_name,
                dockerfile_path
            )

            self.deployment.progress = 65
            db.session.commit()

            self._start_container(
                image_name
            )

            self.deployment.progress = 85
            db.session.commit()

            self._verify_container()

            self.deployment.progress = 100
            self.deployment.status = "Success"
            self.deployment.completed_at = (
                datetime.utcnow()
            )

            self._append_log(
                "Deployment completed successfully."
            )

            db.session.commit()

            return True

        except Exception as exc:

            self.deployment.status = "Failed"
            self.deployment.completed_at = (
                datetime.utcnow()
            )

            self._append_log(
                f"DEPLOYMENT ERROR: {exc}"
            )

            db.session.commit()

            return False

        finally:
            self.cleanup()