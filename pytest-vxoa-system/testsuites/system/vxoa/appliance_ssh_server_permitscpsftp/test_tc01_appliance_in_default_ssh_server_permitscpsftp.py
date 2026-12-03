import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.appliance_ssh_server_permitscpsftp,
    pytest.mark.test_tc01_appliance_in_default_ssh_server_permitscpsftp
]
class TestTc01ApplianceInDefaultSshServerPermitscpsftp(SystemVxoaApplianceSshServerPermitscpsftpTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59940 : test_tc01_appliance_in_default_ssh_server_permitscpsftp
    1.Configure the appliance to default setting of SSH server permit-scp-sftp
    2.Try SCP via Mgmt, LAN and WAN Interface
    3.Try SFTP via Mgmt, LAN and WAN Interface
    author: bharath.g-m
    """

    def init(self):
        # vxa wan0
        self.spa_wan0 = self.tb_para['ecva-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['ecva-lan0-ip']

    def test_tc01_appliance_in_default_ssh_server_permitscpsftp(self):
        self.step.genStep("Default setting of ssh permit scp and sftp on appliance")
        try:
            self.spsessions[0].execute("no ssh server permit-scp-sftp")
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
            time.sleep(5)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.verifySshServerConfig(ssh_server='yes', permitscpsftp='no')
        # Check for scp
        # with Mgmt-intf
        self.step.genStep("Try scp with Mgmt-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.sps[0]['mgmt_addr'],
                                       '/var/home/root', 'test.txt', type='scp')
        logger.info(output)
        assert_true("exec request failed" in output,"scp failed as expected")
        ## with LAN interface
        self.step.genStep("Try scp with LAN-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.spa_lan0,
                                    '/var/home/root', 'test.txt', type='scp')
        logger.info(output)
        assert_true("exec request failed" in output, "scp failed as expected")
        ## with WAN interface
        self.step.genStep("Try scp with WAN-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.spa_wan0,
                                    '/var/home/root', 'test.txt', type='scp')
        logger.info(output)
        assert_true("exec request failed" in output, "scp failed as expected")
        ##
        # Check for sftp
        ####
        # with Mgmt-intf
        self.step.genStep("Try sftp with Mgmt-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.sps[0]['mgmt_addr'],
                                   '/var/home/root', 'test.txt', type='sftp', expected_sucess=False)
        logger.info(output)
        assert_true("subsystem request failed" in output, "sftp failed as expected")
        ### with LAN interface
        self.step.genStep("Try sftp with LAN-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.spa_lan0,
                                    '/var/home/root', 'test.txt', type='sftp', expected_sucess=False)
        logger.info(output)
        assert_true("subsystem request failed" in output, "sftp failed as expected")
        ### with WAN interface
        self.step.genStep("Try sftp with WAN-intf")
        output = self.tryscpsftpaccess(self.sps[0]['login'], self.sps[0]['password'], self.spa_wan0,
                                    '/var/home/root', 'test.txt', type='sftp', expected_sucess= False)
        logger.info(output)
        assert_true("subsystem request failed" in output, "sftp failed as expected")
        # erase network memory
        self.systemNetworkMemoryErase()
    def tearDown(self):
        try:
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            time.sleep(5)