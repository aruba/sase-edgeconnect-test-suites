import time
import random
import re

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_efpc_template import SystemEFPCTemplate
from templates.gms.gms_efpc_template import GmsEFPCTemplate
from api.common.session_manager import (
    SessionManager,
    ApplianceSessionContext,
    GmsSessionContext
)


pytestmark = [
    pytest.mark.test_enforce_password_criteria_esw_798,
    pytest.mark.test_GMS_enforce_password_maintenance_requirement
]

class TestEnforcePasswordMaintenanceRequirement(SystemEFPCTemplate, GmsEFPCTemplate, TestCase):
    """
    Verify GMS Enforce Password Maintenance Requirement
    author: Santhosh
    Category/group: Switching
    Feature: Enforce_Password_Criteria
    Task-id: ESW-978 / TE-1472
    Supported version: 9.6.x

    STEPS:
    1. Initialize GMS and Appliance Sessions
    2. Fetch and verify default advanced properties from GMS
    3. Enable enforcePasswordCriteria in GMS advanced properties
    4. Configure password policy parameters (min/max length, uppercase, lowercase, digit, special symbol) via GMS or appliance CLI
    5. Create users with various password combinations to test enforcement
    6. Validate password policy enforcement for each configuration
    7. Attempt to create users with invalid passwords and verify error messages
    8. Verify that once enforcePasswordCriteria is enabled, it cannot be disabled
    9. Check user access and permissions after creation
    10. Remove test users created during the tests
    11. Restore GMS and appliance settings to their original state
    12. Ensure no residual configuration remains that could affect subsequent tests

    Each testcase method describes its own specific configuration and validation steps in its docstring.
    """
    def setUp(self):
        # Initialize base templates
        SystemEFPCTemplate.setUp(self)
        GmsEFPCTemplate.setUp(self)
        self.step = StepGenerator(self.__class__.__doc__)
        if not hasattr(self, 'sps'):
            self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        if not hasattr(self, 'spsessions'):
            self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.sys_mode = getSystemMode(self.spsessions[1])
        # Helper mappings for advanced property key variants
        self._adv_key_variants = {
            'enforcePasswordCriteria': ['enforcePasswordCriteria'],
            'upperCase': ['requireUpperCase', 'upperCase'],
            'lowerCase': ['requireLowerCase', 'lowerCase'],
            'digit': ['requireDigit', 'digit'],
            'specialSymbol': ['requireSpecialSymbol', 'specialSymbol']
        }
        self._adv_props_cache = self._get_advanced_props_safe()
        self._enforce_key = self._resolve_adv_key('enforcePasswordCriteria')
        self._enforce_enabled_at_start = self._adv_props_cache.get(self._enforce_key, False)

    def tearDown(self):
        # Cleanup from templates
        try:
            SystemEFPCTemplate.tearDown(self)
            GmsEFPCTemplate.tearDown(self)
        except Exception as e:
            self.step.genInfo(f"Error during tearDown: {str(e)}")

    def _get_advanced_props_safe(self):
        try:
            return getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        except Exception as e:
            self.step.genInfo(f"Failed to fetch advanced properties: {e}")
            return {}

    def _resolve_adv_key(self, canonical):
        props = self._adv_props_cache or {}
        for variant in self._adv_key_variants.get(canonical, [canonical]):
            if variant in props:
                return variant
        # fall back to first variant
        return self._adv_key_variants.get(canonical, [canonical])[0]

    def _update_advanced_property(self, canonical, value, persist=True):
        key = self._resolve_adv_key(canonical)
        props = self._get_advanced_props_safe()
        props[key] = value
        if persist:
            putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, props)
            # give orchestrator time to persist
            time.sleep(5)
        return key, props[key]

    def _unique_username(self, base):
        return f"{base}_{int(time.time())}_{random.randint(100,999)}"

    def _get_current_min_len_cli(self):
        # Use internal query to read current min length
        out = self.spsessions[0].execute('internal q i s /aaa/auth/passwd')
        match = re.search(r'/aaa/auth/passwd/min-len\s*=\s*(\d+)', out)
        if match:
            return int(match.group(1))
        # Fallback parse from error message if exists later
        return 8

    def test_01_enforce_password_criteria_by_default_is_false_in_GMS(self):
        """
        JIRA ID: SPATMN-7798
        Steps:
        1. Fetch advanced properties from GMS.
        2. Verify 'enforcePasswordCriteria' key exists and is False by default.
        """
        self.step.genStep("Step 1: Fetch advanced properties from GMS.")
        self.step.genInfo("Fetching advanced properties from GMS.")
        response = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        self.step.genStep("Step 2: Verify 'enforcePasswordCriteria' key exists and is False by default.")
        self.step.genInfo("Verifying 'enforcePasswordCriteria' key exists and is False by default.")
        assert "enforcePasswordCriteria" in response, "'enforcePasswordCriteria' key not found in response"
        assert response["enforcePasswordCriteria"] is False, "Expected 'enforcePasswordCriteria' to be False by default"

    def test_02_enforce_password_cannot_be_disabled_once_enabled(self):
        """
        JIRA ID: SPATMN-7799
        Steps:
        1. Enable 'enforcePasswordCriteria' in GMS advanced properties if not already enabled.
        2. Attempt to disable 'enforcePasswordCriteria' after enabling.
        3. Verify that disabling is not allowed and property remains enabled.
        """
        if not self._enforce_enabled_at_start:
            self.step.genStep("Step 1: Enable 'enforcePasswordCriteria' in GMS advanced properties if not already enabled.")
            self.step.genInfo("Enabling 'enforcePasswordCriteria' in GMS advanced properties.")
            self._update_advanced_property('enforcePasswordCriteria', True)
        else:
            self.step.genStep("Step 2: 'enforcePasswordCriteria' already enabled.")
            self.step.genInfo("'enforcePasswordCriteria' already enabled.")
        self.step.genStep("Step 3: Attempt to disable 'enforcePasswordCriteria' after enabling.")
        self.step.genInfo("Attempting to disable 'enforcePasswordCriteria' after enabling.")
        key = self._resolve_adv_key('enforcePasswordCriteria')
        props = self._get_advanced_props_safe()
        props[key] = False
        error_raised = False
        try:
            putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, props)
            time.sleep(5)
        except Exception as e:
            error_raised = '400' in str(e) or 'cannot' in str(e).lower()
        self.step.genStep("Step 3: Verify that disabling is not allowed and property remains enabled.")
        self.step.genInfo("Verifying that disabling is not allowed and property remains enabled.")
        final = self._get_advanced_props_safe()
        assert final.get(key) is True or error_raised, "enforcePasswordCriteria should remain enabled and immutable once set"

    # ====================  User Creation and Validation ====================
    def test_03_create_user_and_verify_access(self):
        """
        JIRA ID: SPATMN-7800
        Steps:
        1. Create a new user in GMS with valid credentials.
        2. Verify user creation by checking user list.
        3. Verify user can log in and access GMS advanced properties.
        """
        self.step.genStep("Step 1: Create a new user in GMS with valid credentials.")
        self.step.genInfo("Creating a new user in GMS with valid credentials.")
        user_data = {
            "firstName": "Test",
            "lastName": "User",
            "password": "TestPassword@123",
            "repeatPassword": "TestPassword@123",
            "role": "Admin Manager",
            "status": "Active",
            "username": "testuser"
        }
        response = postGmsRestSession(GmsRestURL.USERS + "?newUser=true", user_data)
        self.step.genStep("Step 2: Verify user creation by checking user list.")
        self.step.genInfo("Verifying user creation by checking user list.")
        getuserdetails = getGmsRestSession(GmsRestURL.USERS)
        user_found = any(user.get("username") == "testuser" for user in getuserdetails)
        assert user_found, "User creation failed or username mismatch"
        self.step.genStep("Step 3: Verify user can log in and access GMS advanced properties.")
        self.step.genInfo("Verifying user can log in and access GMS advanced properties.")
        with GmsSessionContext("testuser", "TestPassword@123"):
            result = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
            assert result is not None, "User cannot access GMS"

    def test_04_password_validation_min_length(self):
        """
        JIRA ID: SPATMN-7801
        Steps:
        1. Attempt to create a user with a password shorter than minimum allowed length.
        2. Verify error message about password length constraints.
        """
        self.step.genStep("Step 1: Attempt to create a user with a password shorter than minimum allowed length.")
        self.step.genInfo("Attempting to create a user with a password shorter than minimum allowed length.")
        user_data = {
            "firstName": "Short",
            "lastName": "Password",
            "password": "Short1!",
            "repeatPassword": "Short1!",
            "role": "Admin Manager",
            "status": "Active",
            "username": "shortpassworduser"
        }
        error_message = ""
        try:
            postGmsRestSession(GmsRestURL.USERS + "?newUser=true", user_data)
        except Exception as e:
            error_message = str(e)
            if hasattr(e, 'read'):
                error_message = e.read().decode('utf-8')
        self.step.genStep("Step 2: Verify error message about password length constraints.")
        self.step.genInfo("Verifying error message about password length constraints.")
        expected_message = "Password must be minimum of 8 characters long and maximum length of 64 characters"
        assert expected_message in error_message, f"Expected error message not found. Got: {error_message}"

    def test_05_password_validation_max_length(self):
        """
        JIRA ID: SPATMN-7802
        Steps:
        1. Attempt to create a user with a password longer than maximum allowed length.
        2. Verify error message about password length constraints.
        """
        self.step.genStep("Step 1: Attempt to create a user with a password longer than maximum allowed length.")
        self.step.genInfo("Attempting to create a user with a password longer than maximum allowed length.")
        long_password = "A" * 65 + "1!"
        user_data = {
            "firstName": "Long",
            "lastName": "Password",
            "password": long_password,
            "repeatPassword": long_password,
            "role": "Admin Manager",
            "status": "Active",
            "username": "longpassworduser"
        }
        error_message = ""
        try:
            postGmsRestSession(GmsRestURL.USERS + "?newUser=true", user_data)
        except Exception as e:
            error_message = str(e)
            if hasattr(e, 'read'):
                error_message = e.read().decode('utf-8')
        self.step.genStep("Step 2: Verify error message about password length constraints.")
        self.step.genInfo("Verifying error message about password length constraints.")
        expected_message = "Password must be minimum of 8 characters long and maximum length of 64 characters"
        assert expected_message in error_message, f"Expected error message not found. Got: {error_message}"

    def test_06_create_user_with_monior_capability_and_verify_access(self):
        """
        JIRA ID: SPATMN-7803
        Steps:
        1. Create a new user in GMS with 'Network Monitor' role.
        2. Verify user creation by checking user list.
        3. Verify user can log in and access GMS advanced properties.
        """
        self.step.genStep("Step 1: Create a new user in GMS with 'Network Monitor' role.")
        self.step.genInfo("Creating a new user in GMS with 'Network Monitor' role.")
        user_data = {
            "firstName": "Test",
            "lastName": "User2",
            "password": "TestPassword@123",
            "repeatPassword": "TestPassword@123",
            "role": "Network Monitor",
            "status": "Active",
            "username": "Monitoruser"
        }
        response = postGmsRestSession(GmsRestURL.USERS + "?newUser=true", user_data)
        self.step.genStep("Step 2: Verify user creation by checking user list.")
        self.step.genInfo("Verifying user creation by checking user list.")
        getuserdetails = getGmsRestSession(GmsRestURL.USERS)
        user_found = any(user.get("username") == "testuser" for user in getuserdetails)
        assert user_found, "User creation failed or username mismatch"
        self.step.genStep("Step 3: Verify user can log in and access GMS advanced properties.")
        self.step.genInfo("Verifying user can log in and access GMS advanced properties.")
        with GmsSessionContext("testuser", "TestPassword@123"):
            result = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
            assert result is not None, "User cannot access GMS"
