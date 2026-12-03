import time
import random
import re

import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_efpc_template import SystemEFPCTemplate
from templates.gms.gms_efpc_template import GmsEFPCTemplate


pytestmark = [
    pytest.mark.test_enforce_password_criteria_esw_798,
    pytest.mark.test_enforce_password_maintenance_requirement_backup

]

class TestEnforcePasswordMaintenanceRequirement(SystemEFPCTemplate, GmsEFPCTemplate, TestCase):
    """
    Verify Appliance Enforce Password Maintenance Requirement
    author: Santhosh
    Category/group: Switching
    Feature: Enforce_Password_Criteria
    Task-id: ESW-978 / TE-1472
    Supported version: 9.6.x

    STEPS:
    1. Initialize Appliance Sessions and ensure appliances are reachable and in a clean state
    2. Fetch and verify default password policy settings from appliance CLI
    3. Enable enforcepasswd and configure password policy parameters (min/max length, uppercase, lowercase, digit, special symbol) via CLI
    4. Create users with various password combinations to test enforcement
    5. Validate password policy enforcement for each configuration
    6. Attempt to create users with invalid passwords and verify error messages
    7. Verify that once enforcepasswd is enabled, it cannot be disabled
    8. Check user access and permissions after creation
    9. Remove test users created during the tests
    10. Restore appliance settings to their original state
    11. Ensure no residual configuration remains that could affect subsequent tests
    12. Debugging: While debugging, make sure to run testcase number 1 and 2 in test_GMS_enforce_password_maintenance_requirement as mandatory testcases which enable enforce password criteria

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

    def test_01_enforce_password_criteria_disabled_by_default_on_appliance(self):
        """
        JIRA ID: SPATMN-7804
        Steps:
        1. Query appliance CLI for /aaa/auth/passwd/enforcepasswd.
        2. Verify 'enforcepasswd' is disabled by default.
        """
        self.step.genStep("Step 1: Query appliance CLI for /aaa/auth/passwd/enforcepasswd.")
        self.step.genInfo("Querying appliance CLI for /aaa/auth/passwd/enforcepasswd.")
        output = self.spsessions[0].execute('internal q i s /aaa/auth/passwd')
        self.step.genStep("Step 2: Verify 'enforcepasswd' is disabled by default.")
        self.step.genInfo("Verifying 'enforcepasswd' is disabled by default.")
        match = re.search(r'/aaa/auth/passwd/enforcepasswd\s*=\s*(\w+)', output)
        value = match.group(1).lower()
        assert value == 'false', "Appliance enforce password should be false by default"

    def test_02_enable_enforce_password_criteria_on_appliance_through_CLI(self):
        """
        JIRA ID: SPATMN-7805
        Steps:
        1. Enable 'enforcepasswd' on the appliance via CLI.
        2. Query appliance CLI for /aaa/auth/passwd/enforcepasswd after enabling.
        3. Verify 'enforcepasswd' is set to 'true'.
        """
        self.step.genStep("Step 1: Enable 'enforcepasswd' on the appliance via CLI.")
        self.step.genInfo("Enabling 'enforcepasswd' on the appliance via CLI.")
        output = self.spsessions[0].execute('internal q i s /aaa/auth/passwd')
        pre = re.search(r'/aaa/auth/passwd/enforcepasswd\s*=\s*(\w+)', output)
        self.spsessions[0].execute('config terminal')
        cli_output = self.spsessions[0].execute('aaa authentication login password enable')
        if "Enable Enforce Password Policy" in cli_output:
            self.spsessions[0].execute('yes')
            time.sleep(5)
        self.step.genStep("Step 2: Query appliance CLI for /aaa/auth/passwd/enforcepasswd after enabling.")
        self.step.genInfo("Querying appliance CLI for /aaa/auth/passwd/enforcepasswd after enabling.")
        post_out = self.spsessions[0].execute('internal q i s /aaa/auth/passwd')
        self.step.genStep("Step 3: Verify 'enforcepasswd' is set to 'true'.")
        self.step.genInfo("Verifying 'enforcepasswd' is set to 'true'.")
        post_match = re.search(r'/aaa/auth/passwd/enforcepasswd\s*=\s*(\w+)', post_out)
        assert post_match and post_match.group(1).lower() == 'true', "Failed to enable enforce password criteria"

    def test_03_Verify_in_appliance_that_once_Enforced_password_is_enabled_it_cannot_be_disabled(self):
        """
        JIRA ID: SPATMN-7806
        Steps:
        1. Query appliance CLI for /aaa/auth/passwd/enforcepasswd to check if enabled.
        2. Attempt to disable 'enforcepasswd' after it is enabled.
        3. Verify that disabling is not allowed and error is shown.
        """
        self.step.genStep("Step 1: Query appliance CLI for /aaa/auth/passwd/enforcepasswd to check if enabled.")
        self.step.genInfo("Querying appliance CLI for /aaa/auth/passwd/enforcepasswd to check if enabled.")
        out = self.spsessions[0].execute('internal q i s /aaa/auth/passwd')
        enabled_match = re.search(r'/aaa/auth/passwd/enforcepasswd\s*=\s*(\w+)', out)
        if not enabled_match or enabled_match.group(1).lower() != 'true':
            self.spsessions[0].execute('config terminal')
            self.spsessions[0].execute('aaa authentication login password enable')
            time.sleep(5)
        self.step.genStep("Step 2: Attempt to disable 'enforcepasswd' after it is enabled.")
        self.step.genInfo("Attempting to disable 'enforcepasswd' after it is enabled.")
        cli_output = self.spsessions[0].execute('internal set modify - /aaa/auth/passwd/enforcepasswd value bool false')
        self.step.genStep("Step 3: Verify that disabling is not allowed and error is shown.")
        self.step.genInfo("Verifying that disabling is not allowed and error is shown.")
        assert re.search(r'cannot be disabled|Return code:\s*1', cli_output, re.I), "Expected immutable setting error not found"

    def test_04_password_min_length_enforced(self):
        """
        JIRA ID: SPATMN-7807
        Steps:
        1. Query appliance CLI for current min password length.
        2. Attempt to create a user with password shorter than min-len.
        3. Verify error about minimum password length.
        """
        self.step.genStep("Step 1: Query appliance CLI for current min password length.")
        self.step.genInfo("Querying appliance CLI for current min password length.")
        min_len = self._get_current_min_len_cli()
        self.spsessions[0].execute('config terminal')
        self.step.genStep("Step 2: Attempt to create a user with password shorter than min-len.")
        self.step.genInfo("Attempting to create a user with password shorter than min-len.")
        short_pw = 'A@1'  # deliberately short
        cli_output = self.spsessions[0].execute(f'username {self._unique_username("minlenusr")} password {short_pw}')
        self.step.genStep("Step 3: Verify error about minimum password length.")
        self.step.genInfo("Verifying error about minimum password length.")
        assert f"Minimum password length allowed is {min_len}" in cli_output, \
            f"Expected minimum length error for {min_len}, got: {cli_output}"

    def test_05_password_max_length_enforced(self):
        """
        JIRA ID: SPATMN-7808
        Steps:
        1. Attempt to create a user with password longer than max-len (64).
        2. Verify error about maximum password length.
        """
        self.step.genStep("Step 1: Attempt to create a user with password longer than max-len (64).")
        self.step.genInfo("Attempting to create a user with password longer than max-len (64).")
        self.spsessions[0].execute('config terminal')
        long_pw = 'A'*65 + '@1'  # >64
        user = self._unique_username('maxlenusr')
        cli_output = self.spsessions[0].execute(f'username {user} password {long_pw}')
        self.step.genStep("Step 2: Verify error about maximum password length.")
        self.step.genInfo("Verifying error about maximum password length.")
        assert "Maximum password length allowed is 64" in cli_output, \
            f"Expected maximum length error not found. Output: {cli_output}"

    def test_06_password_min_length_configurable(self):
        """
        JIRA ID: SPATMN-7809
        Steps:
        1. Set minimum password length to 12 via CLI.
        2. Attempt to create user with password shorter than 12, expect error.
        """
        self.step.genStep("Step 1: Set minimum password length to 12 via CLI.")
        self.step.genInfo("Setting minimum password length to 12 via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password min-len 12')
        user = self._unique_username('minlen12usr')
        cli_output = self.spsessions[0].execute(f'username {user} password Test@123')  # length 8
        self.step.genStep("Step 2: Attempt to create user with password shorter than 12, expect error.")
        self.step.genInfo("Attempting to create user with password shorter than 12, expect error.")
        assert "Minimum password length allowed is 12" in cli_output, \
            f"Expected minimum password length 12 error not found. Output: {cli_output}"

    def test_07_create_user_and_validate_presence(self):
        """
        JIRA ID: SPATMN-7810
        Steps:
        1. Create user with valid password length.
        2. Verify user is present in 'show usernames' output.
        """
        self.step.genStep("Step 1: Create user with valid password length.")
        self.step.genInfo("Creating user with valid password length.")
        self.spsessions[0].execute('config terminal')
        user = self._unique_username('validlenusr')
        self.spsessions[0].execute(f'username {user} password {lab_credentials.get("test_user_password")}')
        self.step.genStep("Step 2: Verify user is present in 'show usernames' output.")
        self.step.genInfo("Verifying user is present in 'show usernames' output.")
        cli_output = self.spsessions[0].execute('show usernames')
        assert user in cli_output, f"{user} not found in show usernames output"

    def test_08_password_upper_case_enforced(self):
        """
        JIRA ID: SPATMN-7811
        Steps:
        1. Set 'useuppercase' to true via CLI.
        2. Attempt to create user with/without uppercase, expect error or success.
        """
        self.step.genStep("Step 1: Set 'useuppercase' to true via CLI.")
        self.step.genInfo("Setting 'useuppercase' to true via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password useuppercase true')

        self.step.genStep("Step 2: Attempt to create user with/without uppercase, expect error or success.")
        self.step.genInfo("Attempting to create user with/without uppercase, expect error or success.")
        # Test with a password without uppercase
        cli_output = self.spsessions[0].execute('username testuser5 password test@123a@ser!')
        assert "Password must contain at least one Capital alphabet" in cli_output, \
            "Expected uppercase letter validation error not found"

        # Test with a password containing uppercase
        cli_output = self.spsessions[0].execute('username testuser6 password Tetest@123L@ser!')
        assert "testuser6" in self.spsessions[0].execute('show usernames'), \
            "User creation failed despite valid uppercase password"

    def test_09_password_upper_case_not_enforced(self):
        """
        JIRA ID: SPATMN-7812
        Steps:
        1. Set 'useuppercase' to false via CLI.
        2. Create user without uppercase, verify creation succeeds.
        """
        self.step.genStep("Step 1: Set 'useuppercase' to false via CLI.")
        self.step.genInfo("Setting 'useuppercase' to false via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password useuppercase false')

        self.step.genStep("Step 2: Create user without uppercase, verify creation succeeds.")
        self.step.genInfo("Creating user without uppercase, verify creation succeeds.")
        # Generate a unique username to avoid conflicts
        user = self._unique_username('testuser7')

        # Test with a password without uppercase
        cli_output = self.spsessions[0].execute(f'username {user} password test@123p@ser!')
        assert user in self.spsessions[0].execute('show usernames'), \
            f"User creation failed despite upper-case not being enforced. Output: {cli_output}"

    def test_10_password_lower_case_enforced(self):
        """
        JIRA ID: SPATMN-7813
        Steps:
        1. Set 'uselowercase' to true via CLI.
        2. Attempt to create user with/without lowercase, expect error or success.
        """
        self.step.genStep("Step 1: Set 'uselowercase' to true via CLI.")
        self.step.genInfo("Setting 'uselowercase' to true via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password uselowercase true')

        self.step.genStep("Step 2: Attempt to create user with/without lowercase, expect error or success.")
        self.step.genInfo("Attempting to create user with/without lowercase, expect error or success.")
        # Test with a password without lowercase
        cli_output = self.spsessions[0].execute('username testuser8 password TEST@ZSJDGBCGDJD')
        assert "Password must contain at least one Lowercase alphabet" in cli_output, \
            "Expected lowercase letter validation error not found"

        # Test with a password containing lowercase
        cli_output = self.spsessions[0].execute('username testuser9 password Test123Lczs@ser!')
        assert "testuser9" in self.spsessions[0].execute('show usernames'), \
            "User creation failed despite valid lowercase password"

    def test_11_password_lower_case_not_enforced(self):
        """
        JIRA ID: SPATMN-7814
        Steps:
        1. Set 'uselowercase' to false via CLI.
        2. Create user without lowercase, verify creation succeeds.
        """
        self.step.genStep("Step 1: Set 'uselowercase' to false via CLI.")
        self.step.genInfo("Setting 'uselowercase' to false via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password uselowercase false')

        self.step.genStep("Step 2: Create user without lowercase, verify creation succeeds.")
        self.step.genInfo("Creating user without lowercase, verify creation succeeds.")
        # Test with a password without lowercase
        cli_output = self.spsessions[0].execute('username testuser10 password TEST@L$ERT3SFGGSD1')
        assert "testuser10" in self.spsessions[0].execute('show usernames'), \
            "User creation failed despite lower-case not being enforced"

    def test_12_password_digit_enforced(self):
        """
        JIRA ID: SPATMN-7815
        Steps:
        1. Set 'usedigit' to true via CLI.
        2. Attempt to create user with/without digit, expect error or success.
        """
        self.step.genStep("Step 1: Set 'usedigit' to true via CLI.")
        self.step.genInfo("Setting 'usedigit' to true via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password usedigit true')

        self.step.genStep("Step 2: Attempt to create user with/without digit, expect error or success.")
        self.step.genInfo("Attempting to create user with/without digit, expect error or success.")
        # Test with a password without a digit
        cli_output = self.spsessions[0].execute('username testuser11 password Test@CVSJGHHdsfsdf')
        assert "Password must contain at least one digit" in cli_output, \
            "Expected digit validation error not found"

        # Test with a password containing a digit
        cli_output = self.spsessions[0].execute('username testuser12 password Test@192546sdfg$')
        assert "testuser12" in self.spsessions[0].execute('show usernames'), \
            "User creation failed despite valid digit password"

    def test_13_password_digit_not_enforced(self):
        """
        JIRA ID: SPATMN-7816
        Steps:
        1. Set 'usedigit' to false via CLI.
        2. Create user without digit, verify creation succeeds.
        """
        self.step.genStep("Step 1: Set 'usedigit' to false via CLI.")
        self.step.genInfo("Setting 'usedigit' to false via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password usedigit false')

        self.step.genStep("Step 2: Create user without digit, verify creation succeeds.")
        self.step.genInfo("Creating user without digit, verify creation succeeds.")
        # Test with a password without a digit
        cli_output = self.spsessions[0].execute('username testuser13 password Test@sdfkjshdguhdgfbh')
        assert "testuser13" in self.spsessions[0].execute('show usernames'), \
            "User creation failed despite digit not being enforced"

    def test_14_password_special_symbol_enforced(self):
        """
        JIRA ID: SPATMN-7817
        Steps:
        1. Set 'usespecial-characte' to true via CLI.
        2. Attempt to create user with/without special symbol, expect error or success.
        """
        self.step.genStep("Step 1: Set 'usespecial-characte' to true via CLI.")
        self.step.genInfo("Setting 'usespecial-characte' to true via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password usespecial-characte true')

        self.step.genStep("Step 2: Attempt to create user with/without special symbol, expect error or success.")
        self.step.genInfo("Attempting to create user with/without special symbol, expect error or success.")
        # Test with a password without a special symbol
        cli_output = self.spsessions[0].execute('username testuser14 password Test934754373839')
        assert "Password must contain at least one Special character" in cli_output, \
            "Expected special character validation error not found"

        # Test with a password containing a special symbol
        cli_output = self.spsessions[0].execute('username testuser15 password Test@L@!serwqgfd')
        assert "testuser15" in self.spsessions[0].execute('show usernames'), \
            "User creation failed despite valid special character password"

    def test_15_password_special_symbol_not_enforced(self):
        """
        JIRA ID: SPATMN-7818
        Steps:
        1. Set 'usespecial-characte' to false via CLI.
        2. Create user without special symbol, verify creation succeeds.
        """
        self.step.genStep("Step 1: Set 'usespecial-characte' to false via CLI.")
        self.step.genInfo("Setting 'usespecial-characte' to false via CLI.")
        self.spsessions[0].execute('config terminal')
        self.spsessions[0].execute('aaa authentication login password usespecial-characte false')

        self.step.genStep("Step 2: Create user without special symbol, verify creation succeeds.")
        self.step.genInfo("Creating user without special symbol, verify creation succeeds.")
        # Generate a unique username to avoid conflicts
        user = self._unique_username('testuser16')

        # Test with a password without a special symbol
        cli_output = self.spsessions[0].execute(f'username {user} password Test843541286laser')
        assert user in self.spsessions[0].execute('show usernames'), \
            f"User creation failed despite special symbol not being enforced. Output: {cli_output}"

    def test_16_password_must_not_contain_username(self):
        """
        JIRA ID: SPATMN-7819
        Steps:
        1. Attempt to create user with password containing username.
        2. Verify error about password containing username.
        """
        self.step.genStep("Step 1: Attempt to create user with password containing username.")
        self.step.genInfo("Attempting to create user with password containing username.")
        self.spsessions[0].execute('config terminal')

        # Test with a password containing the username
        cli_output = self.spsessions[0].execute('username testuser17 password testuser17@123')
        self.step.genStep("Step 2: Verify error about password containing username.")
        self.step.genInfo("Verifying error about password containing username.")
        assert "Password has the username" in cli_output, \
            f"Expected validation error for password containing username not found. Output: {cli_output}"

    def test_17_password_must_not_match_previous_history(self):
        """
        JIRA ID: SPATMN-7820
        Steps:
        1. Set password history and min-len, create user, attempt to reuse password.
        2. Verify error about password matching previous history.
        """
        self.step.genStep("Step 1: Set password history and min-len, create user, attempt to reuse password.")
        self.step.genInfo("Setting password history and min-len, creating user, attempting to reuse password.")
        self.spsessions[0].execute('config terminal')

        # Set password history and minimum length to enforce
        self.spsessions[0].execute('aaa authentication login password history 5')
        self.spsessions[0].execute('aaa authentication login password min-len 8')

        # Create a user and set an initial password
        self.spsessions[0].execute('username testuser18 password L@ser1237')

        # Attempt to reuse the same password
        cli_output = self.spsessions[0].execute('username testuser18 password L@ser1237')
        self.step.genStep("Step 2: Verify error about password matching previous history.")
        self.step.genInfo("Verifying error about password matching previous history.")
        assert "Password matches with previous history" in cli_output, \
            f"Expected validation error for password matching history not found. Output: {cli_output}"

    def test_18_password_must_not_contain_common_name(self):
        """
        JIRA ID: SPATMN-7821
        Steps:
        1. Attempt to create user with password containing a common dictionary word.
        2. Verify error about password containing common name.
        """
        self.step.genStep("Step 1: Attempt to create user with password containing a common dictionary word.")
        self.step.genInfo("Attempting to create user with password containing a common dictionary word.")
        self.spsessions[0].execute('config terminal')

        # Use a unique password to avoid history conflicts
        cli_output = self.spsessions[0].execute('username testuser19 password admin@12345')
        self.step.genInfo(f"CLI output: {cli_output}")

        # Error to be validated Password matches with Common dictionary of words
        self.step.genStep("Step 2: Verify error about password containing common name.")
        self.step.genInfo("Verifying error about password containing common name.")
        assert "Password matches with Common dictionary of words" in cli_output, \
            f"Expected validation error for password containing common name not found. Output: {cli_output}"

    @classmethod
    def teardown_class(cls):
        if not hasattr(cls, 'step'):
            doc = cls.__doc__ if cls.__doc__ else "Teardown Step"
            cls.step = StepGenerator(doc)
        cls.step.genStep("Starting class-level teardown")
        # Cleanup from templates
        try:
            SystemEFPCTemplate.tearDown(cls)
            GmsEFPCTemplate.tearDown(cls)
        except Exception as e:
            cls.step.genInfo(f"Error during teardown_class: {str(e)}")

        # Delete test users created during the tests
        try:
            cls.spsessions[0].execute('config terminal')
            # Predefined users
            users_to_delete = ['minlenusr', 'maxlenusr', 'minlen12usr', 'validlenusr',
                               'testuser5', 'testuser6', 'testuser7', 'testuser8',
                               'testuser9', 'testuser10', 'testuser11', 'testuser12',
                               'testuser13', 'testuser14', 'testuser15', 'testuser16',
                               'testuser17', 'testuser18', 'testuser19']
            # Add dynamically created users
            if hasattr(cls, 'dynamic_users'):
                users_to_delete.extend(cls.dynamic_users)

            for user in users_to_delete:
                cls.spsessions[0].execute(f'no username {user}')
            cls.step.genStep("teardown_class executed")
        except Exception as e:
            cls.step.genInfo(f"Error during user cleanup: {str(e)}")