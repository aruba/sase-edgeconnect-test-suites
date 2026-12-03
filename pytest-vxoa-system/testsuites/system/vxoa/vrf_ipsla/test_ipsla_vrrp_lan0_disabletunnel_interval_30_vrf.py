import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_vrrp_lan0_disabletunnel_interval_30_vrf
]
class TestIpslaVRRPLan0DisableTunnelInterval30vrf(system_vxoa_ipsla_vrf_temp,SystemVxoaVRFTemp,TestCase):
    """
    VXOA: IP SLA - VRRP monitor - set monitor type=vrrp-mon ; interface =lan0 ; interval =30 sec;down-action=disable tunnel & up-action=enable tunnel
    author: Natasha
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('c'),
            ApMgmGlobals.getApplianceByIndex('b')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnel_names = []

        self.interface = None
        self.keep_alive_interval = 30
        self.mark_up_after_x_succeed = 2
        self.mark_down_after_x_Failed = 1
        self.monitor_sampling_interval = 30

        self.down_action = None
        self.up_action = None
        self.comment = ""
        self.metric_default = 50



        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs_info = createSpecificTgInfos(['TGA2'],
                                              params_match_rule='full')
        self.testbed_eth0_gateway = self.drive_data['mgmt_gw'][0]
        self.tga = self.tgs_info[0]  # Traffic Generator A

        self.spb_wan0_ip = self.tb_para['ECVA-WAN0']
        self.spb2_wan0_ip = self.tb_para['ECVC-WAN0']
        self.init()

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.up_action = self.drive_data['up_action'][3]
        self.monitor_type = self.drive_data['monitor_type'][2]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][5]
        self.mgr_vrrp_monitor = self.drive_data['mgr_vrrp_monitor'][1]
        self.opr_vrrp_monitor = self.drive_data['opr_vrrp_monitor'][1]
        self.default_prio = '128'

        self.vrf_init()
        self.interface = [[self.drive_data["apply_vrf_interface"][2]], [self.drive_data["apply_vrf_interface"][0]]]
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])


    def before(self):
        self.createPassthroughTunnel()
        self.step.genStep('Configure VRRP on appliance.')
        vrrp_cmds1 = ["interface lan0 vrrp 11 ip %s" % self.tb_para['VRRP_AB-IP'], "interface lan0 vrrp 11 version 2", "interface lan0 vrrp 11 admin up", "interface lan0 vrrp 11 timers advertise 1"
                     ,"interface lan0 vrrp 11 priority 160" ]
        vrrp_cmds2 = ["interface lan0 vrrp 11 ip %s" % self.tb_para['VRRP_AB-IP'], "interface lan0 vrrp 11 version 2", "interface lan0 vrrp 11 admin up", "interface lan0 vrrp 11 timers advertise 1"
                     ,"interface lan0 vrrp 11 priority %s" % self.default_prio]

        for cmd in vrrp_cmds1:
            self.spsessions[0].execute(cmd)
        time.sleep(30)
        for cmd in vrrp_cmds2:
            self.spsessions[2].execute(cmd)

    def after(self):
        self.deletePassthroughTunnel()
        self.step.genInfo("Remove vrrp on appliance")
        self.spsessions[0].execute("no interface lan0 vrrp 11")
        self.spsessions[2].execute("no interface lan0 vrrp 11")

        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])


    def checkDownResults(self):
        sess = self.spsessions[0]
        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Down - IP SLA Disabled")
        count1 = response.count("Up - IP SLA Disabled")
        if count == 1 or count1 == 1:
            self.step.genInfo("IP SLA disable the tunnel.")
        else:
            assert_true(False, 'Disable tunnel failed.')

    def checkUpResults(self):
        sess = self.spsessions[0]
        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Up - Active")
        if count == 1:
            self.step.genInfo("Tunnels resotre to up/active.")
        else:
            assert_true(False, 'Enable tunnel failed.')

    def shutdownInterface(self):
        sess = self.spsessions[0]
        self.step.genStep('Shut down interface')
        sess.execute('interface lan0 shutdown')

    def upInterface(self):
        sess = self.spsessions[0]
        self.step.genStep('Shut down interface')
        sess.execute('no interface lan0 shutdown')
    def test_ipsla_vrrp_lan0_disabletunnel_interval_30_vrf(self):
        self.systemVxoaIPSLAvrfTemp()
