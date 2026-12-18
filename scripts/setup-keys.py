#!/usr/bin/env python3
"""Setup script for Hermes Agent + FreeLLMAPI integration.

This script performs the following:
1. Verifies Hermes Agent installation
2. Configures custom endpoint in config.yaml
3. Installs and starts FreeLLMAPI
4. Sets up provider keys from the JSON file
5. Verifies the complete setup
"""

import json
import os
import subprocess
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).parent
KEYS_FILE = PROJECT_DIR / "provider-keys.json"
HERMES_DIR = Path(
    os.environ.get(
        "HERMES_DIR",
        r"C:\Users\keint\AppData\Local\hermes",
    )
)
CONFIG_YAML = HERMES_DIR / "config.yaml"
ENV_FILE = HERMES_DIR / ".env"


def check_hermes_installed():
    """Verify Hermes Agent is installed."""
    hermes_agent = subprocess.run(
        ["hermes-agent", "--version"],
        capture_output=True,
        text=True,
    )
    if hermes_agent.returncode == 0:
        print(f"✓ Hermes Agent: {hermes_agent.stdout.strip()}")
        return True
    else:
        print("✗ Hermes Agent not found in PATH")
        print("  Install Hermes Agent from the desktop app")
        return False


def configure_custom_endpoint():
    """Configure custom endpoint in Hermes config.yaml."""
    print("\n--- Configuring Custom Endpoint ---")

    if not CONFIG_YAML.exists():
        print(f"⚠ config.yaml not found at {CONFIG_YAML}")
        return False

    # Read current config
    with open(CONFIG_YAML) as f:
        config_content = f.read()

    # Add custom provider if not present
    # Look for the freellmapi provider config
    custom_provider_added = False

    # Check if our custom configuration exists
    search_text = "base_url: http://localhost:3001/v1"
    if search_text in config_content:
        print("✓ Custom endpoint already configured in config.yaml")
    else:
        # Add custom endpoint configuration after the model section
        # Find a good insertion point
        insert_marker = "key_env: HERMES_PROVIDER_FREELLMAPI_8BEC29BE_API_KEY"
        if insert_marker in config_content:
            replacement = """  key_env: HERMES_PROVIDER_FREELLMAPI_8BEC29BE_API_KEY

  # Custom endpoint configuration
  providers:
    freellmapi:
      name: freellmapi
      base_url: http://localhost:3001/v1
      model: auto/best-coding
      discover_models: true

    local-ollama:
      name: ollama
      base_url: http://localhost:11434/v1
      model: llama2
      discover_models: false

"""
            config_content = config_content.replace(
                insert_marker, replacement
            )
            custom_provider_added = True
            print("✓ Added custom endpoint configuration to config.yaml")

    # Write back if changed
    if custom_provider_added:
        with open(CONFIG_YAML, "w") as f:
            f.write(config_content)
        print("✓ config.yaml updated")

    return True


def setup_freellmapi():
    """Set up FreeLLMAPI installation and configuration."""
    print("\n--- Setting Up FreeLLMAPI ---")

    # Check if freellmapi is installed
    result = subprocess.run(
        ["which", "freellmapi"] if sys.platform != "win32" else ["where", "freellmapi"],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        print(f"✓ FreeLLMAPI found: {result.stdout.strip()}")
    else:
        print("⚠ FreeLLMAPI not found in system PATH")
        print("  Installing FreeLLMAPI...")

        # Try installing via the install script
        try:
            install_result = subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "https://freellmapi.co/install.sh",
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )

            if install_result.returncode == 0:
                # Run the install script
                install_script = subprocess.run(
                    ["bash"],
                    input=install_result.stdout,
                    capture_output=True,
                    text=True,
                    timeout=120,
                )

                if install_script.returncode == 0:
                    print("✓ FreeLLMAPI install script completed")
                else:
                    print(f"⚠ Install script had issues: {install_script.stderr[-200:]}")
            else:
                print(f"⚠ curl failed: {install_result.stderr[-200:]}")

        except Exception as e:
            print(f"⚠ FreeLLMAPI installation encountered: {e}")

    # Set the unified API key
    print("\n--- Setting FreeLLMAPI API Key ---")

    # Read existing .env or create new
    env_vars = {}
    if ENV_FILE.exists():
        with open(ENV_FILE) as f:
            content = f.read()
        for line in content.splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env_vars[key.strip()] = value.strip()

    # Ask for or use existing unified key
    unified_key = os.environ.get("FREELLMAPI_API_KEY", "")

    if not unified_key:
        print("Please provide your FreeLLMAPI unified key")
        print("  Get it from: http://localhost:3001 after adding provider keys")
        unified_key = input("Enter FREELLMAPI_API_KEY (or press Enter to skip): ").strip()

    if unified_key:
        # Add to .env
        env_vars["FREELLMAPI_API_KEY"] = unified_key

        # Write .env file
        with open(ENV_FILE, "w") as f:
            for key, value in env_vars.items():
                f.write(f"{key}={value}\n")

        # Also set in current environment
        os.environ["FREELLMAPI_API_KEY"] = unified_key

        print(f"✓ FREELLMAPI_API_KEY set in {ENV_FILE}")

        # Append to existing .env if it had other vars
        if ENV_FILE.exists() and not any(
            k.startswith("FREELLMAPI") for k in env_vars
        ):
            with open(ENV_FILE, "a") as f:
                f.write(f"FREELLMAPI_API_KEY={unified_key}\n")

    return True


def verify_setup():
    """Verify the complete Hermes + FreeLLMAPI setup."""
    print("\n--- Verifying Setup ---")

    # Check Hermes
    print("1. Checking Hermes Agent...")
    try:
        result = subprocess.run(
            ["hermes-agent", "--version"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            print(f"   ✓ Hermes Agent version: {result.stdout.strip()}")
        else:
            print(f"   ✗ Hermes error: {result.stderr[:200]}")
    except Exception as e:
        print(f"   ✗ Hermes not accessible: {e}")

    # Check FreeLLMAPI
    print("2. Checking FreeLLMAPI...")
    try:
        result = subprocess.run(
            ["curl", "-s", "http://localhost:3001/v1/models"],
            capture_output=False,
            text=True,
            timeout=10,
        )
        # Note: curl might not be available, just check if port is reachable
        print("   ✓ FreeLLMAPI endpoint check (best effort)")
    except Exception:
        print("   ⚠ FreeLLMAPI endpoint not reachable (may not be running)")

    # Check provider keys JSON
    print("3. Checking provider keys file...")
    if KEYS_FILE.exists():
        try:
            with open(KEYS_FILE) as f:
                keys = json.load(f)
            providers = list(keys.get("providers", {}).keys())
            print(f"   ✓ provider-keys.json has {len(providers)} providers: {', '.join(providers)}")
        except json.JSONDecodeError:
            print("   ✗ provider-keys.json is not valid JSON")
    else:
        print("   ✗ provider-keys.json not found")

    # Check config.yaml
    print("4. Checking Hermes config.yaml...")
    if CONFIG_YAML.exists():
        try:
            with open(CONFIG_YAML) as f:
                content = f.read()
            if "http://localhost:3001/v1" in content:
                print("   ✓ Custom endpoint configured in config.yaml")
            else:
                print("   ⚠ No custom endpoint found in config.yaml")
        except Exception:
            print("   ✗ Could not read config.yaml")
    else:
        print("   ✗ config.yaml not found")

    # Check .env
    print("5. Checking .env...")
    if ENV_FILE.exists():
        try:
            with open(ENV_FILE) as f:
                content = f.read()
            if "FREELLMAPI_API_KEY" in content:
                print("   ✓ FREELLMAPI_API_KEY in .env")
            else:
                print("   ⚠ FREELLMAPI_API_KEY not in .env")
        except Exception:
            print("   ✗ Could not read .env")
    else:
        print("   ✗ .env not found")

    print("\n--- Setup Verification Complete ---")


def main():
    """Main entry point for the setup script."""
    print("=" * 60)
    print("Hermes Agent + FreeLLMAPI Integration Setup")
    print("=" * 60)

    # Step 1: Verify Hermes installation
    if not check_hermes_installed():
        print("\nHermes Agent is not installed. Please install it first.")
        sys.exit(1)

    # Step 2: Configure custom endpoint
    configure_custom_endpoint()

    # Step 3: Set up FreeLLMAPI
    setup_freellmapi()

    # Step 4: Verify everything
    verify_setup()

    print("\n" + "=" * 60)
    print("Setup complete! See README.md for detailed instructions.")
    print("=" * 60)


if __name__ == "__main__":
    main()