import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_audit_logs
]
class TestIpsInlineAuditLogs(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify audit logs for ips inline
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Configure IDS mode with Default profile on appliances as start reference state
      2. Apply default signature profile to appliances
      3. Disable IDS/IPS
      4. Verify expected audit logs
      5. Change IDS/IPS Mode to ids
      6. Verify expected audit logs
      7. Create non-default profile
      8. Apply non-default profile to appliances
      9. Verify expected audit logs
     10. Change IDS/IPS Mode from ids to ips inline
     11. Verify expected audit logs
     12. Change IDS/IPS mode from ips inline to ips lookaside
     13. Verify expected audit logs
     14. Change IDS/IPS mode from ips lookaside to ips inline
     15. Verify expected audit logs
     16. Change IDS/IPS Mode back to ids to from ips inline
     17. Verify expected audit logs
    """

    def init(self):
        self.customprofile = "custom1"

    def test_ips_inline_audit_logs(self):
        #nepks = {}
        #for sp_name in [self.sp1['name'], self.sp2['name']]:
        #    nepks[sp_name] = getApplianceID(sp_name)

        self.step.genStep("Configure IDS mode with Default profile on appliances as start reference state")
        self.apply_ids_ips(mode='ids')
        self.verify_ids_ips_state(mode='ids')
        self.apply_signature_profile_to_appliance(profile="Default")

        # Disable IDS/IPS
        start_time = time.time()
        self.apply_ids_ips(mode='disabled')
        end_time = time.time()
        audit_logs = self.get_audit_logs(start_time=start_time, end_time=end_time)
        name = "Enable or Disable IDS/IPS"
        result = "Enable or Disable IDS/IPS Action: New State: disabled"
        hostname1 = self.sp1['name']
        hostname2 = self.sp2['name']
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")
        #self.verify_ids_ips_state(mode='disabled')

        # Change IDS/IPS Mode to ids
        start_time = time.time()
        self.apply_ids_ips(mode='ids')
        time.sleep(120)        # Delay for updating signatures on appliances
        end_time = time.time()
        audit_logs = self.get_audit_logs(start_time=start_time, end_time=end_time)
        #self.verify_ids_ips_state(mode='ids')
        name = "Enable or Disable IDS/IPS"
        result = "Enable or Disable IDS/IPS Action: New State: ids"
        hostname1 = self.sp1['name']
        hostname2 = self.sp2['name']
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")
        name = "Update Signature IDS/IPS"
        result = "COMPLETE: IDS Signature Uploaded. Profile: Default_S5 updated on Appliance"
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")

        # Create non-default profile
        self.create_signature_profile(profile=self.customprofile)

        # Apply non-default profile to appliances
        start_time = time.time()
        self.apply_signature_profile_to_appliance(profile=self.customprofile)
        self.customprofile = self.customprofile + "_S5"
        time.sleep(120)        # Delay for updating signatures on appliances
        end_time = time.time()
        audit_logs = self.get_audit_logs(start_time=start_time, end_time=end_time)
        name = "Update Signature IDS/IPS"
        result = "COMPLETE: IDS Signature Uploaded. Profile: %s updated on Appliance" % self.customprofile
        hostname1 = self.sp1['name']
        hostname2 = self.sp2['name']
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")

        # Change IDS/IPS Mode from ids to ips inline
        start_time = time.time()
        self.apply_ids_ips(mode='ips_inline')
        time.sleep(120)               # Delay for updating signatures on appliances
        end_time = time.time()
        audit_logs = self.get_audit_logs(start_time=start_time, end_time=end_time)
        self.verify_ids_ips_state(mode='ips_inline')
        name = "Enable or Disable IDS/IPS"
        result = "Enable or Disable IDS/IPS Action: New State: ips_inline"
        hostname1 = self.sp1['name']
        hostname2 = self.sp2['name']
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")
        name = "Update Signature IDS/IPS"
        result = "COMPLETE: IDS Signature Uploaded. Profile: %s updated on Appliance" % self.customprofile
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")

        # Change IDS/IPS Mode from ips_inline to ips_lookaside
        start_time = time.time()
        self.apply_ids_ips(mode='ips_lookaside')
        time.sleep(120)               # Delay for updating signatures on appliances
        end_time = time.time()
        audit_logs = self.get_audit_logs(start_time=start_time, end_time=end_time)
        self.verify_ids_ips_state(mode='ips_lookaside')
        name = "Enable or Disable IDS/IPS"
        result = "Enable or Disable IDS/IPS Action: New State: ips_performant"
        hostname1 = self.sp1['name']
        hostname2 = self.sp2['name']
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")
        name = "Update Signature IDS/IPS"
        result = "COMPLETE: IDS Signature Uploaded. Profile: %s updated on Appliance" % self.customprofile
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")

        # Change IDS/IPS Mode from ips_lookaside to ips_inline
        start_time = time.time()
        self.apply_ids_ips(mode='ips_inline')
        time.sleep(120)               # Delay for updating signatures on appliances
        end_time = time.time()
        audit_logs = self.get_audit_logs(start_time=start_time, end_time=end_time)
        self.verify_ids_ips_state(mode='ips_inline')
        name = "Enable or Disable IDS/IPS"
        result = "Enable or Disable IDS/IPS Action: New State: ips_inline"
        hostname1 = self.sp1['name']
        hostname2 = self.sp2['name']
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")
        name = "Update Signature IDS/IPS"
        result = "COMPLETE: IDS Signature Uploaded. Profile: %s updated on Appliance" % self.customprofile
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")

        # Change IDS/IPS Mode back to ids to from ips_inline
        start_time = time.time()
        self.apply_ids_ips(mode='ids')
        time.sleep(120)               # Delay for updating signatures on appliances
        end_time = time.time()
        audit_logs = self.get_audit_logs(start_time=start_time, end_time=end_time)
        self.verify_ids_ips_state(mode='ids')
        name = "Enable or Disable IDS/IPS"
        result = "Enable or Disable IDS/IPS Action: New State: ids"
        hostname1 = self.sp1['name']
        hostname2 = self.sp2['name']
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")
        name = "Update Signature IDS/IPS"
        result = "COMPLETE: IDS Signature Uploaded. Profile: %s updated on Appliance" % self.customprofile
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname1), "Expected Audit log not found")
        assert_true(self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result, hostName=hostname2), "Expected Audit log not found")
