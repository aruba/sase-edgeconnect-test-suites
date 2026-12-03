import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.test_179_te_1134_verify_mgmt_svcs_vrf_files_location
]
class Test1134VerifyMgmtSvcsVrfFilesLocation(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-72273: VXOA-62670, TE-1134 - Verification management services vrf run time files location.
    Management services files netflowd_vrf_name, ntpd_vrf_name, sshd_vrf_name, snmpd_vrf_name files location is
    changed from /tmp to /var/run due to vulnerability.
    features: management services
    Steps:
    1. Verify there are no management services run time files in /tmp.
    2. Verify management services run time files present in /var/run.

    author: npadala
    """
    def init(self):
        self.mgmt_svcs_files = self.drive_data["mgmt_svcs_files"]
        self.interfaces = [self.dep_interfaces[1]]

    def test_179_te_1134_verify_mgmt_svcs_vrf_files_location(self):
        self.updateMGMTServices(self.sp1['name'], netflowd=self.interfaces[0], ntpd=self.interfaces[0], snmpd=self.interfaces[0])
        # Not testing sshd_vrf_name file, to test this we need to set non default interface for ssh mgmt svcs instead of any,
        # After setting non default interface for ssh mgmt svcs, we are loosing connection to SPA management IP.
        time.sleep(20)
        applianceCliToShell(self.allspsessions[0])
        self.step.genStep("Verify there are no management services run time files in /tmp.")
        self.allspsessions[0].execute("cd /tmp")
        cmd_output = self.allspsessions[0].execute("ls -larth | grep vrf")
        self.step.genInfo("There should not be any Management services vrf files in '/tmp' directory.")
        self.step.genInfo('Output of "ls -larth | grep vrf" command in "/tmp" directory is: %s' % cmd_output)
        assert_equal('', cmd_output, 'Management services vrf files %s are present in /tmp' % cmd_output)

        self.step.genStep("Verify management services run time files present in /var/run.")
        self.allspsessions[0].execute("cd /var/run")
        cmd_output = self.allspsessions[0].execute("ls -larth | grep vrf")
        self.step.genInfo("Expected Management services vrf files in '/var/run' directory: %s" % self.mgmt_svcs_files)
        self.step.genInfo('Output of "ls -larth | grep vrf" command in "/var/run" directory is: %s' % cmd_output)
        for file in self.mgmt_svcs_files:
            assert_true(file in cmd_output, 'Management services vrf file %s is not present in /var/run' % file)

    def tearDown(self):
        self.updateMGMTServices(self.sp1['name'], netflowd="any", ntpd="any", snmpd="any")
        for sess in self.allspsessions:
            sess.close()


