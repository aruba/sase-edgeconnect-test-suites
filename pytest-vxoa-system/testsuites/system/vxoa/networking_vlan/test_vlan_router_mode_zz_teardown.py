import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_router,
    pytest.mark.networking_vlan,
    pytest.mark.TestVlanRouterModeZZTeardown
]
class TestVlanRouterModeZZTeardown(TestCase):
    """
    vxoa-4169:VLAN_Router_Mode_ZZ_Teardown
    Change vxa from current mode to Server Mode
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # vxa
        self.sps = ApMgmGlobals.getApplianceByIndex('auto-vxa')
        self.sps['mgmt_addr'] = str(self.drive_data['mgmt_ip'][1])
        self.step.genInfo("vxa sps: %s" % self.sps)
        self.spsession = ApplianceSession(self.sps)

        # Switch from server to other modes, should configure network label on vm mgmt0 by invoking vmware APIs
        self.vmInst = VmWareTools(self.drive_data['vm_host'][0], self.drive_data['vm_host'][1],
                                  self.drive_data['vm_host'][2], self.drive_data['vm_host'][3])
        # target mode
        self.target_mode = self.drive_data['target_mode'][0]

    def test_VlanRouterModeZZTeardown(self):
        self.step.genInfo("Tear down begins")
        # # Switch appliance from current mode to target mode
        # self.step.genStep("Switch appliance from current mode to Server mode.")
        # self.spsession.execute("system mode server")
        # self.spsession.execute("system mode server inbound-max-bw 0")
        # self.spsession.execute("system mode server outbound-max-bw 4000")
        # self.spsession.execute("write memory")
        #
        # # reboot
        # self.step.genStep("Reboot appliance.")
        # self.spsession.execute("write memory")
        # self.spsession.execute("reboot")
        #
        # # config vm mgmt0 from <redacted-ip> to <redacted-ip>
        # self.step.genStep("Login host via vsphere client.")
        # self.vmInst.vSphereLogin()
        # vm_name = self.drive_data['vm_name'][0]
        # # "wan0-vxa" is for server mode mgmt0
        # # "VM Network" is for router mode mgmt0
        # network_name = self.drive_data['vm_network_label'][0]
        # self.step.genStep("On vsphere change vm '%s' mgmt0 network label to '%s'." % (vm_name, network_name))
        # self.vmInst.changeVmNic(vm_name, network_name)
        # self.step.genInfo("Sleep 90 seconds.")
        # time.sleep(90)
        # self.step.genStep("Disconnect vSphere host.")
        # self.vmInst.disconnectHost()
        #
        # # wait for reboot
        # self.spsession.close()
        # self.step.genInfo("Sleep 60 seconds.")
        # time.sleep(60)
        #
        # # regain vxa session
        self.step.genStep("check appliance session")
        self.sps['mgmt_addr'] = str(self.drive_data['mgmt_ip'][0])
        self.step.genInfo("check vxa sps: %s" % self.sps)
        self.spsession = ApplianceSession(self.sps)

        # # verify mode
        # self.step.genStep("Verify appliance switches to %s mode." % self.target_mode)
        # sys_info = getSystemInfo(self.spsession)
        # assert_equal(self.target_mode, sys_info['System Mode'])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.spsession.execute('write memory')
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)