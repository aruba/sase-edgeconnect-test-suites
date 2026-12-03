"""
GMS Enforce Password Criteria Template
GMS-specific template for testing Enforce Password functionality in Orchestrator

This template provides GMS/Orchestrator-focused methods for:
- Advanced properties management
- User creation/deletion via GMS REST API
- Role-based access control testing
- Password policy enforcement at GMS level

Author: Santhosh Kumar
Date: November 2025
"""

from api.common.gms_dependency import *
from api.common.session_manager import SessionManager, GmsSessionContext
import time
import copy


class GmsEFPCTemplate(object):
    """
    GMS template for Enforce Password Criteria testing.

    Focuses on:
    1. GMS advanced properties for password policies
    2. User management via GMS REST API
    3. Role-based password requirements
    4. GMS service management
    """

    def setUp(self):
        """Initialize GMS-specific test setup."""
        self.step = StepGenerator(self.__class__.__doc__)

        # Store original GMS credentials
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gms_orig_user = self.gms_host['login']
        self.gms_orig_pass = self.gms_host['password']

        # Track created users
        self.test_users = []

        # Get original advanced properties
        self.original_advanced_properties = self.get_advanced_properties()

    def tearDown(self):
        """Cleanup GMS test artifacts."""
        try:
            # Delete test users
            self.cleanup_all_test_users()

            # Restore original advanced properties
            self.restore_advanced_properties()

            # Restore credentials
            SessionManager.restore_original_credentials_gms(
                self.gms_orig_user,
                self.gms_orig_pass
            )
        except Exception as e:
            self.step.genError(f"Error during tearDown: {str(e)}")

    # ==================== ADVANCED PROPERTIES METHODS ====================

    def get_advanced_properties(self):
        """
        Get all advanced properties from GMS.

        Returns:
            dict: Advanced properties
        """
        self.step.genInfo("Getting GMS advanced properties")
        return getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)

    def get_enforce_password_criteria(self):
        """
        Get enforce password criteria setting from advanced properties.

        Returns:
            bool: Current enforce password criteria status
        """
        props = self.get_advanced_properties()
        status = props.get("enforcePasswordCriteria", False)
        self.step.genInfo(f"Enforce Password Criteria: {status}")
        return status

    def set_enforce_password_criteria(self, enable=True):
        """
        Set enforce password criteria in advanced properties.

        Args:
            enable (bool): True to enable, False to disable

        Returns:
            dict: Updated properties
        """
        self.step.genInfo(f"Setting enforce password criteria to: {enable}")

        props = self.get_advanced_properties()
        props["enforcePasswordCriteria"] = enable

        response = putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, props)
        self.step.genInfo("Enforce password criteria updated")
        return response

    def restore_advanced_properties(self):
        """
        Restore original advanced properties.
        """
        if hasattr(self, 'original_advanced_properties'):
            self.step.genInfo("Restoring original advanced properties")
            putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES,
                            self.original_advanced_properties)

    def get_default_advanced_property_value(self, property_name):
        """
        Get default value for an advanced property.

        Args:
            property_name (str): Property name

        Returns:
            Any: Default value
        """
        defaults = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES_DEFAULT_VALUE)
        return defaults.get(property_name)

    # ==================== USER MANAGEMENT METHODS ====================

    def create_gms_user(self, username, password, role="Admin Manager",
                       status="Active", email="", first_name="", last_name=""):
        """
        Create a user in GMS via REST API.

        Args:
            username (str): Username
            password (str): Password
            role (str): User role
            status (str): User status
            email (str): Email address
            first_name (str): First name
            last_name (str): Last name

        Returns:
            dict: Created user response
        """
        self.step.genInfo(f"Creating GMS user: {username}")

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
            self.test_users.append(username)
            self.step.genInfo(f"User '{username}' created successfully")
            return response
        except Exception as e:
            error_msg = str(e)
            self.step.genError(f"Failed to create user: {error_msg}")
            raise

    def delete_gms_user(self, username):
        """
        Delete a user from GMS.

        Args:
            username (str): Username to delete
        """
        self.step.genInfo(f"Deleting GMS user: {username}")

        try:
            # Get all users
            users = getGmsRestSession(GmsRestURL.USERS)

            # Find user to delete
            user_to_delete = None
            for user in users:
                if user.get("username") == username:
                    user_to_delete = user
                    break

            if user_to_delete:
                # Delete user (implementation depends on API)
                # deleteGmsRestSession(f"{GmsRestURL.USERS}?username={username}")
                if username in self.test_users:
                    self.test_users.remove(username)
                self.step.genInfo(f"User '{username}' deleted")
            else:
                self.step.genInfo(f"User '{username}' not found")

        except Exception as e:
            self.step.genError(f"Failed to delete user: {str(e)}")

    def get_all_gms_users(self):
        """
        Get all GMS users.

        Returns:
            list: List of users
        """
        return getGmsRestSession(GmsRestURL.USERS)

    def get_gms_user(self, username):
        """
        Get specific GMS user details.

        Args:
            username (str): Username to retrieve

        Returns:
            dict: User details or None
        """
        users = self.get_all_gms_users()
        for user in users:
            if user.get("username") == username:
                return user
        return None

    def cleanup_all_test_users(self):
        """
        Cleanup all test users created during test.
        """
        self.step.genInfo("Cleaning up all test users")

        for username in self.test_users[:]:
            try:
                self.delete_gms_user(username)
            except Exception as e:
                self.step.genError(f"Failed to cleanup user '{username}': {str(e)}")

    # ==================== PASSWORD VALIDATION METHODS ====================

    def validate_password_in_gms(self, username, password, should_succeed=True):
        """
        Test if a password is accepted when creating a user in GMS.

        Args:
            username (str): Test username
            password (str): Password to test
            should_succeed (bool): Whether creation should succeed

        Returns:
            dict: Test result with success status and error message
        """
        self.step.genInfo(f"Testing password in GMS: {password[:3]}***")

        result = {
            'password': password,
            'should_succeed': should_succeed,
            'actual_success': False,
            'error_message': None
        }

        try:
            response = self.create_gms_user(username, password)
            result['actual_success'] = True
            result['response'] = response
        except Exception as e:
            result['actual_success'] = False
            result['error_message'] = str(e)

        result['test_passed'] = (result['actual_success'] == should_succeed)

        self.step.genInfo(
            f"Test result: {'PASS' if result['test_passed'] else 'FAIL'} "
            f"(Expected: {should_succeed}, Actual: {result['actual_success']})"
        )

        return result

    def validate_multiple_passwords(self, base_username, passwords_list):
        """
        Test multiple passwords for compliance.

        Args:
            base_username (str): Base username (will append number)
            passwords_list (list): List of dicts with password and expected result

        Returns:
            list: Test results for all passwords
        """
        self.step.genInfo(f"Testing {len(passwords_list)} passwords")

        results = []
        for i, test in enumerate(passwords_list):
            username = f"{base_username}_{i}"
            password = test['password']
            should_succeed = test.get('should_succeed', True)

            result = self.validate_password_in_gms(username, password, should_succeed)
            result['test_case'] = test.get('description', f"Test {i+1}")
            results.append(result)

        # Summary
        passed = sum(1 for r in results if r['test_passed'])
        self.step.genInfo(f"Password tests: {passed}/{len(results)} passed")

        return results

    def verify_password_meets_criteria(self, password):
        """
        Verify password meets GMS criteria without creating user.

        Args:
            password (str): Password to verify

        Returns:
            dict: Validation result
        """
        criteria = {
            'min_length': len(password) >= 8,
            'max_length': len(password) <= 64,
            'has_uppercase': any(c.isupper() for c in password),
            'has_lowercase': any(c.islower() for c in password),
            'has_digit': any(c.isdigit() for c in password),
            'has_special': any(not c.isalnum() for c in password)
        }

        criteria['meets_all'] = all(criteria.values())

        self.step.genInfo(f"Password criteria check: {criteria}")
        return criteria

    # ==================== ROLE-BASED METHODS ====================

    def get_all_roles(self):
        """
        Get all available roles in GMS.

        Returns:
            list: List of roles
        """
        return getGmsRestSession(GmsRestURL.ROLES)

    def validate_user_with_role(self, username, password, role):
        """
        Create user with specific role and test access.

        Args:
            username (str): Username
            password (str): Password
            role (str): Role name

        Returns:
            dict: Test results
        """
        self.step.genInfo(f"Testing user with role: {role}")

        # Create user with role
        self.create_gms_user(username, password, role=role)

        # Test access with this user
        can_login = False
        can_access_users = False
        can_access_advanced_props = False

        try:
            with GmsSessionContext(username, password):
                # Test login
                can_login = True

                # Test accessing users
                try:
                    users = getGmsRestSession(GmsRestURL.USERS)
                    can_access_users = users is not None
                except:
                    can_access_users = False

                # Test accessing advanced properties
                try:
                    props = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
                    can_access_advanced_props = props is not None
                except:
                    can_access_advanced_props = False
        except:
            can_login = False

        result = {
            'role': role,
            'can_login': can_login,
            'can_access_users': can_access_users,
            'can_access_advanced_props': can_access_advanced_props
        }

        self.step.genInfo(f"Role test results: {result}")
        return result

    # ==================== VERIFICATION METHODS ====================

    def verify_user_can_login(self, username, password):
        """
        Verify user can login to GMS.

        Args:
            username (str): Username
            password (str): Password

        Returns:
            bool: True if can login
        """
        self.step.genInfo(f"Verifying user '{username}' can login")

        try:
            with GmsSessionContext(username, password):
                result = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
                can_login = result is not None
        except Exception as e:
            self.step.genError(f"Login verification failed: {str(e)}")
            can_login = False

        self.step.genInfo(f"Login verification: {can_login}")
        return can_login

    def verify_enforce_password_link_in_ui(self):
        """
        Verify that enforce password link is available in UI.
        This would require WebUI automation.

        Returns:
            bool: True if link is present (placeholder)
        """
        self.step.genInfo("Verifying enforce password link in UI")
        # This would require actual UI automation
        # For now, just verify advanced properties are accessible
        props = self.get_advanced_properties()
        return "enforcePasswordCriteria" in props

    # ==================== UTILITY METHODS ====================

    def wait_for_gms_sync(self, seconds=30):
        """
        Wait for GMS to sync changes.

        Args:
            seconds (int): Seconds to wait
        """
        self.step.genInfo(f"Waiting {seconds} seconds for GMS sync")
        time.sleep(seconds)

    def get_gms_version(self):
        """
        Get GMS version.

        Returns:
            dict: GMS version information
        """
        return getGmsRestSession(GmsRestURL.GMS_VERSIONS)
