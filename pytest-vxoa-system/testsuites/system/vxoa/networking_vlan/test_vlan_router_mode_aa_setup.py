import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_router,
    pytest.mark.networking_vlan,
    pytest.mark.TestVlanRouterModeAASetup,
    pytest.mark.skip()
]
class TestVlanRouterModeAASetup(TestCase):
    """
    vxoa-4168 : VLAN_Router_Mode_AA_Setup
    Change vxa from current mode to Dual Router mode.
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # vxa
        self.sps = ApMgmGlobals.getApplianceByIndex('auto-vxa')
        self.step.genInfo("current sps: %s" % self.sps)
        self.spsession = ApplianceSession(self.sps)

        # testbed params
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # tga4 eth1: <redacted-ip>
        self.tg_dp_ip = self.tb_para['TG1_DPIP']
        # spa wan0: <redacted-ip>
        self.sp_wan = self.tb_para['SP1_APPIP']
        # wanem2 eth2: <redacted-ip>
        self.wanem_dp_ip = self.tb_para['WANEM_DPIP1']

        # tga5 eth1: <redacted-ip>
        self.tg_dp_ip1 = self.tb_para['TG12_DPIP']
        # spa wan1: <redacted-ip>
        self.sp_wan1 = self.tb_para['SP11_APPIP']
        # wanem2 eth3: <redacted-ip>
        self.wanem_dp_ip1 = self.tb_para['WANEM_DPIP2']

        # vxoa version
        self.sp_version = getApplianceVersion(self.spsession, 'first_3d_int')

        # Switch from server to other modes, should configure network label on vm mgmt0 by invoking vmware APIs
        self.vmInst = VmWareTools(self.drive_data['vm_host'][0], self.drive_data['vm_host'][1],
                                  self.drive_data['vm_host'][2], self.drive_data['vm_host'][3])

        # target mode
        self.target_mode = self.drive_data['target_mode'][1]

    def test_VlanRouterModeAASetup(self):
        # Switch appliance from current mode to target mode
        self.step.genStep("Switch appliance from Server to Dual Router mode.")
        ip1 = self.sp_wan
        ip2 = self.sp_wan1
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        if self.sp_version <= 810:
            self.spsession.execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip1, nh1, ip2, nh2))
            self.spsession.execute("write memory")
        else:
            for i in range(2):
                rt = 'rtr%d' % (i + 1)
                wan = 'wan%d' % i
                ip = ip1 if i == 0 else ip2
                nh = nh1 if i == 0 else nh2
                self.spsession.execute("system router %s create interface %s both" % (rt, wan))
                self.spsession.execute("system router %s ip %s /24 nexthop %s vlan 0" % (rt, ip, nh))
                self.spsession.execute("system router %s ip %s inbound-max-bw 0" % (rt, ip))
                self.spsession.execute("system router %s ip %s outbound-max-bw 1000" % (rt, ip))
                self.spsession.execute("system router %s ip %s security-mode 0" % (rt, ip))
            self.spsession.execute("write memory")

        # reboot
        self.step.genStep("Reboot appliance.")
        self.spsession.execute("write memory")
        self.spsession.execute("reboot")

        # config vm mgmt0 from <redacted-ip> to <redacted-ip>
        self.step.genStep("Login host via vsphere client.")
        self.vmInst.vSphereLogin()
        vm_name = self.drive_data['vm_name'][0]
        # "wan0-vxa" is for server mode mgmt0
        # "VM Network" is for router mode mgmt0
        network_name = self.drive_data['vm_network_label'][1]
        self.step.genStep("On vsphere change vm '%s' mgmt0 network label to '%s'." % (vm_name, network_name))
        self.vmInst.changeVmNic(vm_name, network_name)
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)
        self.step.genStep("Disconnect vSphere host.")
        self.vmInst.disconnectHost()

        # wait for reboot
        self.spsession.close()
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

        # regain vxa session
        self.step.genStep("regain appliance session")
        self.sps['mgmt_addr'] = str(self.drive_data['mgmt_ip'][1])
        self.step.genInfo("regain vxa sps: %s" % self.sps)
        self.spsession = ApplianceSession(self.sps)

        # verify mode
        self.step.genStep("Verify appliance switches to %s mode." % self.target_mode)
        sys_info = getSystemInfo(self.spsession)
        assert_equal(self.target_mode, sys_info['System Mode'])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.spsession.execute('write memory')
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)