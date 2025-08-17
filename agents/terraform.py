import subprocess

def run_terraform(module_dir: str, vars: dict, action: str = "apply", auto_approve: bool = False):
    """
    Run Terraform init + plan/apply with provided variables.
    Supports Terraform Cloud remote backend.
    """

    # 1️⃣ Initialize Terraform
    cmd_init = ["terraform", "init", "-input=false"]
    print("Initializing Terraform...")
    subprocess.run(cmd_init, cwd=module_dir, check=True)

    # 2️⃣ Show current workspace (for Terraform Cloud)
    cmd_workspace_show = ["terraform", "workspace", "show"]
    workspace_result = subprocess.run(cmd_workspace_show, cwd=module_dir,
                                      capture_output=True, text=True, check=True)
    workspace = workspace_result.stdout.strip()
    print(f"✅ Using Terraform workspace: {workspace}")

    # 3️⃣ Prepare variable arguments
    var_args = []
    for k, v in vars.items():
        # Convert dicts/booleans to proper HCL strings
        if isinstance(v, bool):
            v_str = "true" if v else "false"
        elif isinstance(v, dict):
            # Terraform map syntax
            items = ", ".join(f'"{key}"="{value}"' for key, value in v.items())
            v_str = f"{{{items}}}"
        else:
            v_str = str(v)
        var_args += ["-var", f"{k}={v_str}"]

    # 4️⃣ Terraform plan
    cmd_plan = ["terraform", "plan", "-input=false"] + var_args
    print("Planning Terraform changes...")
    result = subprocess.run(cmd_plan, cwd=module_dir, capture_output=True, text=True)
    print(result.stdout)

    # 5️⃣ Terraform apply (with confirmation if not auto_approve)
    if action == "apply":
        if not auto_approve:
            confirm = input("Do you want to apply this Terraform plan? (yes/no): ")
            if confirm.lower() != "yes":
                print("❌ Terraform apply cancelled.")
                return result.stdout

        cmd_apply = ["terraform", "apply", "-auto-approve"] + var_args
        print("Applying Terraform changes...")
        subprocess.run(cmd_apply, cwd=module_dir, check=True)
        print("✅ Terraform applied successfully!")

    return result.stdout
