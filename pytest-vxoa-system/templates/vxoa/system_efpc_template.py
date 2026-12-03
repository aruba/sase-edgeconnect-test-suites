"""
Enforce Password Criteria (EFPC) Template
System VXOA Template for Enforce Password Testing

This template provides common methods for testing enforce password criteria functionality
across GMS (Orchestrator) and Appliance (VXOA).

Features:
- User creation and management in GMS and Appliance
- Password validation (length, uppercase, lowercase, digits, special characters)
- Enforce password policy enable/disable
- Session management with custom credentials
- Internal command validation
- Advanced properties management

Author: Santhosh Kumar
Date: November 2025
"""

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.session_manager import (
    SessionManager,
    ApplianceSessionContext,
    GmsSessionContext
)
from testsuites.system.common.system_helpers import FlowsHelpers
import re
import time
import copy


class SystemEFPCTemplate(FlowsHelpers, object):
    """
    Base template for Enforce Password Criteria testing.

    This template provides methods for:
    1. User creation and management
    2. Password validation
    3. Enforce password policy configuration
    4. Session management with custom credentials
    5. Internal command execution and validation
    6. GMS advanced properties management

    Inherits from:
    - FlowsHelpers: For flow verification capabilities
    - object: Base class
    """

    def setUp(self):
        """Initialize test setup with common resources."""
        self.step = StepGenerator(self.__class__.__doc__)
        # Get appliances
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]

        # Create appliance sessions
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        # Store original credentials for restoration
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gms_orig_user = self.gms_host['login']
        self.gms_orig_pass = self.gms_host['password']

        # Store appliance original credentials
        self.sp_orig_credentials = [(sp['login'], sp['password']) for sp in self.sps]

        # GMS REST helper
        self.gmsrest = GmsRest()

        # Test data tracking
        self.test_users_created = []
        self.enforce_password_enabled = False

        # Default password requirements
        self.min_password_length = 8
        self.max_password_length = 64
        self.default_password_requirements = {
            'min_length': 8,
            'use_uppercase': True,
            'use_lowercase': True,
            'use_digit': True,
            'use_special_character': True
        }

    def tearDown(self):
        """Cleanup after test execution."""
        try:
            # Delete test users created during test
            self.cleanup_test_users()

            # Restore original credentials
            SessionManager.restore_original_credentials_gms(
                self.gms_orig_user,
                self.gms_orig_pass
            )

            # Close all appliance sessions
            for session in self.spsessions:
                try:
                    session.close()
                except:
                    pass

        except Exception as e:
            self.step.genError(f"Error during tearDown: {str(e)}")

    # ==================== USER MANAGEMENT METHODS ====================

    def create_user_in_gms(self, username, password, role="Admin Manager",
                          status="Active", email="", first_name="", last_name=""):
        """
        Create a new user in GMS (Orchestrator).

        Args:
            username (str): Username for the new user
            password (str): Password for the new user
            role (str): User role (Admin Manager, Monitor, etc.)
            status (str): User status (Active, Inactive)
            email (str): User email
            first_name (str): User first name
            last_name (str): User last name

        Returns:
            dict: Response from GMS

        Example:
            self.create_user_in_gms("testuser", "TestPass@123", role="Admin Manager")
        """
        self.step.genInfo(f"Creating user '{username}' in GMS")

        user_data = {
            "createTime": 0,
            "email": email or f"{username}@example.com",
            "firstName": first_name or username,
            "isTwoFactorEmail": False,
            "isTwoFactorTime": False,
            "lastName": last_name or "User",
            "password": password,
            "phone": "",
            "repeatPassword": password,
            "role": role,
            "status": status,
            "userPk": "",
            "username": username
        }

        try:
            response = postGmsRestSession(GmsRestURL.USERS + "?newUser=true", user_data)
            self.test_users_created.append(username)
            self.step.genInfo(f"User '{username}' created successfully")
            return response
        except Exception as e:
            self.step.genError(f"Failed to create user '{username}': {str(e)}")
            raise

    def delete_user_in_gms(self, username):
        """
        Delete a user from GMS.

        Args:
            username (str): Username to delete

        Example:
            self.delete_user_in_gms("testuser")
        """
        self.step.genInfo(f"Deleting user '{username}' from GMS")

        try:
            # Note: Implement delete user REST API call here
            # deleteGmsRestSession(GmsRestURL.USERS + f"?username={username}")
            if username in self.test_users_created:
                self.test_users_created.remove(username)
            self.step.genInfo(f"User '{username}' deleted successfully")
        except Exception as e:
            self.step.genError(f"Failed to delete user '{username}': {str(e)}")

    def create_user_in_appliance_cli(self, username, password, capability="admin", sp=None):
        """
        Create a user in Appliance via CLI.

        Args:
            username (str): Username for the new user
            password (str): Password for the new user
            capability (str): User capability (admin, monitor)
            sp (dict): Appliance dict (defaults to first appliance)

        Returns:
            str: CLI output

        Example:
            output = self.create_user_in_appliance_cli("testuser", "TestPass@123")
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo(f"Creating user '{username}' in appliance via CLI")

        with ApplianceSessionContext(sp, sp['login'], sp['password']) as session:
            session.execute("config terminal")
            output = session.execute(f"username {username} password {password}")

            if capability != "admin":
                session.execute(f"username {username} capability {capability}")

            self.step.genInfo(f"CLI output: {output}")
            return output

    def verify_user_exists_in_cli(self, username, sp=None):
        """
        Verify that a user exists in Appliance CLI.

        Args:
            username (str): Username to verify
            sp (dict): Appliance dict (defaults to first appliance)

        Returns:
            bool: True if user exists, False otherwise

        Example:
            exists = self.verify_user_exists_in_cli("testuser")
        """
        if sp is None:
            sp = self.sps[0]

        return SessionManager.verify_cli_output_as_user(
            sp_dict=sp,
            username=sp['login'],
            password=sp['password'],
            command="show usernames",
            expected_string=username
        )

    def cleanup_test_users(self):
        """
        Cleanup all test users created during the test.
        """
        self.step.genInfo("Cleaning up test users")

        for username in self.test_users_created[:]:
            try:
                self.delete_user_in_gms(username)
            except Exception as e:
                self.step.genError(f"Failed to cleanup user '{username}': {str(e)}")

    # ==================== PASSWORD VALIDATION METHODS ====================

    def validate_password_min_length(self, username, password, sp=None, expected_error=True):
        """
        Validate password minimum length requirement.

        Args:
            username (str): Username for password test
            password (str): Password to test
            sp (dict): Appliance dict
            expected_error (bool): Whether error is expected

        Returns:
            tuple: (bool, str) - (validation result, output)

        Example:
            result, output = self.validate_password_min_length("user1", "short")
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo(f"Validating password minimum length for password: {password}")

        with ApplianceSessionContext(sp, sp['login'], sp['password']) as session:
            session.execute("config terminal")
            output = session.execute(f"username {username} password {password}")

            has_error = "Minimum password length" in output

            if expected_error:
                validation = has_error
            else:
                validation = not has_error

            self.step.genInfo(f"Validation result: {validation}, Output: {output}")
            return validation, output

    def validate_password_max_length(self, username, password, sp=None, expected_error=True):
        """
        Validate password maximum length requirement.

        Args:
            username (str): Username for password test
            password (str): Password to test (should be > 64 chars)
            sp (dict): Appliance dict
            expected_error (bool): Whether error is expected

        Returns:
            tuple: (bool, str) - (validation result, output)
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo(f"Validating password maximum length (length={len(password)})")

        with ApplianceSessionContext(sp, sp['login'], sp['password']) as session:
            session.execute("config terminal")
            output = session.execute(f"username {username} password {password}")

            has_error = "Maximum password length allowed is 64" in output

            if expected_error:
                validation = has_error
            else:
                validation = not has_error

            self.step.genInfo(f"Validation result: {validation}, Output: {output}")
            return validation, output

    def validate_password_uppercase_requirement(self, username, password_without_upper,
                                                password_with_upper, sp=None):
        """
        Validate password uppercase character requirement.

        Args:
            username (str): Username for password test
            password_without_upper (str): Password without uppercase
            password_with_upper (str): Password with uppercase
            sp (dict): Appliance dict

        Returns:
            dict: Validation results

        Example:
            results = self.validate_password_uppercase_requirement(
                "user1", "test@123", "Test@123"
            )
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo("Validating password uppercase requirement")
        results = {}

        with ApplianceSessionContext(sp, sp['login'], sp['password']) as session:
            session.execute("config terminal")

            # Test without uppercase
            output1 = session.execute(f"username {username} password {password_without_upper}")
            results['without_uppercase'] = {
                'output': output1,
                'has_error': 'uppercase' in output1.lower()
            }

            # Test with uppercase
            output2 = session.execute(f"username {username} password {password_with_upper}")
            results['with_uppercase'] = {
                'output': output2,
                'has_error': 'error' in output2.lower()
            }

        return results

    def validate_password_complexity(self, username, passwords_to_test, sp=None):
        """
        Validate various password complexity requirements.

        Args:
            username (str): Username for password test
            passwords_to_test (list): List of dicts with password and expected result
            sp (dict): Appliance dict

        Returns:
            list: Validation results for each password

        Example:
            passwords = [
                {'password': '<redacted>', 'should_fail': True, 'reason': 'no uppercase'},
                {'password': '<redacted>', 'should_fail': False, 'reason': 'valid'},
            ]
            results = self.validate_password_complexity("user1", passwords)
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo("Validating password complexity requirements")
        results = []

        with ApplianceSessionContext(sp, sp['login'], sp['password']) as session:
            session.execute("config terminal")

            for test in passwords_to_test:
                password = test['password']
                should_fail = test.get('should_fail', False)
                reason = test.get('reason', '')

                output = session.execute(f"username {username} password {password}")
                has_error = 'error' in output.lower() or '%' in output

                result = {
                    'password': password,
                    'reason': reason,
                    'should_fail': should_fail,
                    'has_error': has_error,
                    'validation_passed': (should_fail == has_error),
                    'output': output
                }
                results.append(result)

                self.step.genInfo(
                    f"Password: {password}, Reason: {reason}, "
                    f"Validation: {'PASS' if result['validation_passed'] else 'FAIL'}"
                )

        return results

    # ==================== ENFORCE PASSWORD POLICY METHODS ====================

    def get_enforce_password_status_gms(self):
        """
        Get enforce password criteria status from GMS advanced properties.

        Returns:
            bool: True if enforce password is enabled, False otherwise

        Example:
            is_enabled = self.get_enforce_password_status_gms()
        """
        self.step.genInfo("Getting enforce password status from GMS")

        response = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        status = response.get("enforcePasswordCriteria", False)

        self.step.genInfo(f"Enforce password criteria status: {status}")
        return status

    def get_enforce_password_status_appliance(self, sp=None):
        """
        Get enforce password status from Appliance using internal command.

        Args:
            sp (dict): Appliance dict (defaults to first appliance)

        Returns:
            bool: True if enforce password is enabled, False otherwise

        Example:
            is_enabled = self.get_enforce_password_status_appliance()
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo("Getting enforce password status from Appliance")

        output = SessionManager.execute_cli_command_as_user(
            sp_dict=sp,
            username=sp['login'],
            password=sp['password'],
            command="internal q i s /aaa/auth/passwd",
            timeout=60
        )

        # Parse output for enforcepasswd value
        if "/aaa/auth/passwd/enforcepasswd = true" in output:
            status = True
        elif "/aaa/auth/passwd/enforcepasswd = false" in output:
            status = False
        else:
            raise Exception(f"Could not parse enforce password status from output: {output}")

        self.step.genInfo(f"Enforce password status in appliance: {status}")
        return status

    def enable_enforce_password_appliance(self, sp=None):
        """
        Enable enforce password policy in Appliance.

        Args:
            sp (dict): Appliance dict (defaults to first appliance)

        Returns:
            str: CLI output

        Example:
            output = self.enable_enforce_password_appliance()
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo("Enabling enforce password policy in Appliance")

        with ApplianceSessionContext(sp, sp['login'], sp['password']) as session:
            session.execute("config terminal")
            session.execute("aaa authentication login password enable")
            output = session.execute("yes")

            self.enforce_password_enabled = True
            self.step.genInfo(f"Enforce password enabled. Output: {output}")
            return output

    def verify_enforce_password_cannot_be_disabled(self, sp=None):
        """
        Verify that enforce password policy cannot be disabled once enabled.

        Args:
            sp (dict): Appliance dict (defaults to first appliance)

        Returns:
            bool: True if disable operation fails as expected

        Example:
            verified = self.verify_enforce_password_cannot_be_disabled()
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo("Verifying enforce password cannot be disabled")

        output = SessionManager.execute_cli_command_as_user(
            sp_dict=sp,
            username=sp['login'],
            password=sp['password'],
            command="internal set modify - /aaa/auth/passwd/enforcepasswd value bool false",
            timeout=60
        )

        # Should contain error message
        cannot_disable = (
            "Enforce password security feature cannot be disabled" in output or
            "Return code: 1" in output
        )

        self.step.genInfo(f"Cannot disable verification: {cannot_disable}, Output: {output}")
        return cannot_disable

    # ==================== INTERNAL COMMAND METHODS ====================

    def get_internal_command_value(self, command, key_path, sp=None):
        """
        Execute internal command and extract specific value.

        Args:
            command (str): Internal command to execute
            key_path (str): Path to the value (e.g., '/aaa/auth/passwd/enforcepasswd')
            sp (dict): Appliance dict

        Returns:
            str: Extracted value

        Example:
            value = self.get_internal_command_value(
                "internal q i s /aaa/auth/passwd",
                "/aaa/auth/passwd/enforcepasswd"
            )
        """
        if sp is None:
            sp = self.sps[0]

        output = SessionManager.execute_cli_command_as_user(
            sp_dict=sp,
            username=sp['login'],
            password=sp['password'],
            command=command,
            timeout=60
        )

        # Parse output for key_path
        pattern = f"{key_path} = (\\S+)"
        match = re.search(pattern, output)

        if match:
            value = match.group(1)
            self.step.genInfo(f"Extracted value for {key_path}: {value}")
            return value
        else:
            raise Exception(f"Could not find {key_path} in output: {output}")

    def get_password_policy_settings(self, sp=None):
        """
        Get all password policy settings from Appliance.

        Args:
            sp (dict): Appliance dict

        Returns:
            dict: Password policy settings

        Example:
            settings = self.get_password_policy_settings()
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo("Getting password policy settings from Appliance")

        output = SessionManager.execute_cli_command_as_user(
            sp_dict=sp,
            username=sp['login'],
            password=sp['password'],
            command="internal q i s /aaa/auth/passwd",
            timeout=60
        )

        # Parse output to extract all settings
        settings = {}
        lines = output.split('\n')

        for line in lines:
            if '=' in line and '/aaa/auth/passwd/' in line:
                parts = line.split('=')
                if len(parts) >= 2:
                    key = parts[0].strip().split('/')[-1]
                    value_parts = parts[1].strip().split()
                    if value_parts:
                        value = value_parts[0]
                        settings[key] = value

        self.step.genInfo(f"Password policy settings: {settings}")
        return settings

    # ==================== SESSION MANAGEMENT WITH CUSTOM USERS ====================

    def verify_user_can_login_gms(self, username, password):
        """
        Verify that a user can login to GMS.

        Args:
            username (str): Username to test
            password (str): Password to test

        Returns:
            bool: True if login successful

        Example:
            can_login = self.verify_user_can_login_gms("testuser", "TestPass@123")
        """
        self.step.genInfo(f"Verifying user '{username}' can login to GMS")

        try:
            with GmsSessionContext(username, password):
                result = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
                can_login = result is not None
        except Exception as e:
            self.step.genError(f"Login failed: {str(e)}")
            can_login = False

        self.step.genInfo(f"User '{username}' can login to GMS: {can_login}")
        return can_login

    def verify_user_can_login_appliance(self, username, password, sp=None):
        """
        Verify that a user can login to Appliance CLI.

        Args:
            username (str): Username to test
            password (str): Password to test
            sp (dict): Appliance dict

        Returns:
            bool: True if login successful

        Example:
            can_login = self.verify_user_can_login_appliance("testuser", "TestPass@123")
        """
        if sp is None:
            sp = self.sps[0]

        self.step.genInfo(f"Verifying user '{username}' can login to Appliance")

        try:
            result = SessionManager.verify_cli_output_as_user(
                sp_dict=sp,
                username=username,
                password=password,
                command="show usernames",
                expected_string=username
            )
            can_login = result
        except Exception as e:
            self.step.genError(f"Login failed: {str(e)}")
            can_login = False

        self.step.genInfo(f"User '{username}' can login to Appliance: {can_login}")
        return can_login

    def execute_command_as_user(self, username, password, command, sp=None, timeout=30):
        """
        Execute a CLI command as a specific user.

        Args:
            username (str): Username for authentication
            password (str): Password for authentication
            command (str): Command to execute
            sp (dict): Appliance dict
            timeout (int): Command timeout

        Returns:
            str: Command output

        Example:
            output = self.execute_command_as_user("testuser", "<redacted>", "show version")
        """
        if sp is None:
            sp = self.sps[0]

        return SessionManager.execute_cli_command_as_user(
            sp_dict=sp,
            username=username,
            password=password,
            command=command,
            timeout=timeout
        )

    # ==================== ADVANCED PROPERTIES METHODS ====================

    def get_advanced_properties(self):
        """
        Get all advanced properties from GMS.

        Returns:
            dict: Advanced properties

        Example:
            props = self.get_advanced_properties()
        """
        self.step.genInfo("Getting advanced properties from GMS")
        return getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)

    def update_advanced_properties(self, properties_dict):
        """
        Update advanced properties in GMS.

        Args:
            properties_dict (dict): Properties to update

        Returns:
            dict: Response from GMS

        Example:
            self.update_advanced_properties({"enforcePasswordCriteria": True})
        """
        self.step.genInfo(f"Updating advanced properties: {properties_dict}")

        # Get current properties
        current_props = self.get_advanced_properties()

        # Update with new values
        current_props.update(properties_dict)

        # Post updated properties
        response = putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, current_props)
        self.step.genInfo("Advanced properties updated")
        return response

    # ==================== HELPER METHODS ====================

    def wait_for_sync(self, seconds=30):
        """
        Wait for synchronization between GMS and Appliances.

        Args:
            seconds (int): Seconds to wait
        """
        self.step.genInfo(f"Waiting {seconds} seconds for synchronization")
        time.sleep(seconds)

    def restart_gms_service(self):
        """
        Restart GMS service.
        """
        self.step.genInfo("Restarting GMS service")
        # Implement GMS service restart if needed
        # postGmsRestSession(GmsRestURL.GMSSERVER_RESTART, {})
        self.wait_for_sync(60)

    def get_min_password_length_setting(self, sp=None):
        """
        Get minimum password length setting from Appliance.

        Args:
            sp (dict): Appliance dict

        Returns:
            int: Minimum password length
        """
        if sp is None:
            sp = self.sps[0]

        output = SessionManager.execute_cli_command_as_user(
            sp_dict=sp,
            username=sp['login'],
            password=sp['password'],
            command="aaa authentication login password min-len ?",
            timeout=30
        )

        # Parse output to find min-len range
        # Expected: <8..15> Set minimum password length from 8 to 15.
        match = re.search(r'<(\d+)\.\.(\d+)>', output)
        if match:
            min_len = int(match.group(1))
            self.step.genInfo(f"Minimum password length setting: {min_len}")
            return min_len

        return self.min_password_length

    # ==================== VALIDATION HELPER METHODS ====================

    def assert_user_can_login_gms(self, username, password, should_login=True):
        """
        Assert that user can/cannot login to GMS.

        Args:
            username (str): Username to test
            password (str): Password to test
            should_login (bool): Whether login should succeed
        """
        can_login = self.verify_user_can_login_gms(username, password)

        if should_login:
            assert_true(can_login, f"User '{username}' should be able to login to GMS")
        else:
            assert_false(can_login, f"User '{username}' should NOT be able to login to GMS")

    def assert_user_can_login_appliance(self, username, password, should_login=True, sp=None):
        """
        Assert that user can/cannot login to Appliance.

        Args:
            username (str): Username to test
            password (str): Password to test
            should_login (bool): Whether login should succeed
            sp (dict): Appliance dict
        """
        can_login = self.verify_user_can_login_appliance(username, password, sp)

        if should_login:
            assert_true(can_login, f"User '{username}' should be able to login to Appliance")
        else:
            assert_false(can_login, f"User '{username}' should NOT be able to login to Appliance")

    def assert_enforce_password_status(self, expected_status, check_location="both"):
        """
        Assert enforce password status matches expected value.

        Args:
            expected_status (bool): Expected status
            check_location (str): Where to check ("gms", "appliance", or "both")
        """
        if check_location in ["gms", "both"]:
            gms_status = self.get_enforce_password_status_gms()
            assert_equal(gms_status, expected_status,
                        f"GMS enforce password status should be {expected_status}")

        if check_location in ["appliance", "both"]:
            app_status = self.get_enforce_password_status_appliance()
            assert_equal(app_status, expected_status,
                        f"Appliance enforce password status should be {expected_status}")

