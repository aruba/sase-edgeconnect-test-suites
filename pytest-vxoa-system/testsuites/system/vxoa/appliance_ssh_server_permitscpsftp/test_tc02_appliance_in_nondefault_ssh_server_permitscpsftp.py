import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.appliance_ssh_server_permitscpsftp,
    pytest.mark.test_tc02_appliance_in_nondefault_ssh_server_permitscpsftp
]
class TestTc02ApplianceInNondefaultSshServerPermitscpsftp(SystemVxoaApplianceSshServerPermitscpsftpTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59941 : test_tc02_appliance_in_nondefault_ssh_server_permitscpsftp
    1.Configure the appliance to non-default setting of SSH server permit-scp-sftp
    2.Try SCP via Mgmt, LAN and WAN Interface
    3.Try SFTP via Mgmt, LAN and WAN Interface
    author: bharath.g-m
    """

    def init(self):
        # vxa wan0
        self.spa_wan0 = self.tb_para['ecva-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['ecva-lan0-ip']

    def test_tc02_appliance_in_nondefault_ssh_server_permitscpsftp(self):
        self.step.genStep("Enable ssh permit scp and sftp on appliance")
        try:
            self.spsessions[0].execute("ssh server permit-scp-sftp")
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
            time.sleep(5)
        self.spsessions = [ApplianceSession(x) for x in self.sps]    
        self.verifySshServerConfig(ssh_server='yes', permitscpsftp='yes')
        ###
        # Chcek for scp
        ###
        # Check with Mgmt-intf
        self.step.genStep("Try scp with Mgmt-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.sps[0]['mgmt_addr'], '/var/home/root', 'test.txt', type='scp')
        logger.info(output)
        assert_false("exec request failed" in output, "scp completed as expected")
        # Check with LAN intf
        self.step.genStep("Try scp with LAN-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.spa_lan0,
                                       '/var/home/root', 'test.txt', type='scp')
        logger.info(output)
        assert_false("exec request failed" in output, "scp completed as expected")
        # Check with WAN intf
        self.step.genStep("Try scp with WAN-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.spa_wan0,
                                       '/var/home/root', 'test.txt', type='scp')
        logger.info(output)
        assert_false("exec request failed" in output, "scp completed as expected")
        ###
        # Check for sftp
        ###
        # Check with Mgmt-intf
        self.step.genStep("Try sftp with Mgmt-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.sps[0]['mgmt_addr'],
                                      '/var/home/root', 'test.txt', type='sftp')
        logger.info(output)
        assert_true("test.txt" in output and "100%" in output, "sftp completed as expected")
        # Check with LAN intf
        self.step.genStep("Try sftp with LAN-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.spa_lan0,
                                       '/var/home/root', 'test.txt', type='sftp')
        logger.info(output)
        assert_true("test.txt" in output and "100%" in output, "sftp completed as expected")
        # Check with WAN intf
        self.step.genStep("Try sftp with WAN-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.spa_wan0,
                                       '/var/home/root', 'test.txt', type='sftp')
        logger.info(output)
        assert_true("test.txt" in output and "100%" in output, "sftp completed as expected")
        # erase network memory
        self.systemNetworkMemoryErase()
    def tearDown(self):
        try:
            applianceCliToShell(self.spsessions[0])
            self.spsessions[0].execute("rm -rf test.txt")
            applianceShellToCli(self.spsessions[0])
            self.spsessions[0].execute("no ssh server permit-scp-sftp")
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            time.sleep(5)