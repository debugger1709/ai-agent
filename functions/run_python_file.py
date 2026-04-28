import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a python file in a specific file path relative to the working directory with some arguments (default value is None)",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to python file to be run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    ),
                description="Arguments to be injected when running the python file",
            ),
        },
        required=["file_path"]
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.lower().endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        command = ['python', target_dir]
        if args:
            command.extend(args)
        complete_process = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30
        )

        output_string=''
        if complete_process.returncode != 0:
            output_string += f'Process exited with code {complete_process.returncode}\n'
        if not complete_process.stdout and not complete_process.stderr:
            output_string += 'No output produced.'
        else:
            if complete_process.stdout:
                output_string += f'STDOUT: {complete_process.stdout}\n'
            if complete_process.stderr:
                output_string += f'STDERR: {complete_process.stderr}'

        return output_string
        
    except Exception as e:
        return f'Error: executing Python file: {e}'