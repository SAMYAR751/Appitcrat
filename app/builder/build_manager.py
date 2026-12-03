
import asyncio
import os
import sys
from pathlib import Path
from datetime import datetime


class BuildManager:

    @staticmethod
    async def run(
        project,
        target,
        output_dir,
        on_output=None
    ):
        project_path = Path(project["path"]).resolve()
        output_dir = Path(output_dir).resolve()

        if target not in ("windows", "apk"):
            raise ValueError("Unsupported build target.")

        if not (project_path / "main.py").is_file():
            raise FileNotFoundError("Project main.py was not found.")

        output_dir.mkdir(parents=True, exist_ok=True)

        logs_dir = (
            output_dir.parent.parent
            / "logs"
        )
        logs_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = logs_dir / f"{project['name']}_{target}_{timestamp}.log"

        command = [
            sys.executable,
            "-m",
            "flet",
            "build",
            target,
            str(project_path),
            "--output",
            str(output_dir),
            "--product",
            project["name"],
            "--project",
            project["name"].lower().replace(" ", "_"),
            "--bundle-id",
            project.get("bundle_id", "com.example.myapp"),
            "--build-version",
            project.get("version", "1.0.0"),
            "--build-number",
            "1",
            "--yes",
            "--no-rich-output"
        ]

        if os.name == "nt":
            creation_flags = getattr(
                asyncio.subprocess,
                "CREATE_NO_WINDOW",
                0
            )
        else:
            creation_flags = 0

        lines = []

        def emit(line):
            lines.append(line)

            if on_output:
                on_output(line)

        emit("$ " + " ".join(command))
        emit("Starting " + target + " build...")

        process = await asyncio.create_subprocess_exec(
            *command,
            cwd=str(project_path),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
            creationflags=creation_flags
        )

        try:
            while True:
                line = await process.stdout.readline()

                if not line:
                    break

                decoded = line.decode(
                    "utf-8",
                    errors="replace"
                ).rstrip()

                emit(decoded)

            return_code = await process.wait()

        except asyncio.CancelledError:
            process.kill()
            await process.wait()
            raise

        except Exception:
            if process.returncode is None:
                process.kill()
                await process.wait()
            raise

        success = return_code == 0

        emit(
            "Build completed."
            if success
            else f"Build failed with exit code {return_code}."
        )

        log_file.write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

        return {
            "success": success,
            "return_code": return_code,
            "log": str(log_file),
            "output": str(output_dir)
        }
