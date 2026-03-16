import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="write the provided content to a specified file relative to a working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of the python script to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="Arguments to pass to the python script",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.exists(target_file) or not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not os.path.splitext(target_file)[1] == '.py':
            return f'Error: "{file_path}" is not a Python file'
        result = ""
        command = ["python", target_file]
        if args:
            command.extend(args)
        complete_process = subprocess.run(command,
                                          capture_output=True,
                                          cwd=working_directory,
                                          timeout=30000,
                                          text=True)

        if not complete_process.returncode == 0:
            result += "Process exited with code X\n"
        if not complete_process.stdout and not complete_process.stderr:
            result += "No output produced\n"
        else:
            if complete_process.stdout:
                result += "STDOUT: " + complete_process.stdout + "\n"
            if complete_process.stderr:
                result += "STDERR: " + complete_process.stderr + "\n"
        return result
    except Exception as e:
        return f"Error: executing Python file: {e}"