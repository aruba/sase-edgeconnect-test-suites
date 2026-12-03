import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_ping_data_decreasevrrpprio_interval_30_vrf
]
class TestIpslaPingDataDecreaseVrrpPrioInterval30vrf(system_vxoa_ipsla_vrf_temp,SystemVxoaVRFTemp,TestCase):
    """
    VXOA: IP SLA - Ping monitor - set monitor type=ping ; address =X.X.X.X; Interface= data ; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec;down-action=decrease vrrp prio & up-action=Vrrp default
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

        self.vrf_init()
        self.interface = [[self.drive_data["apply_vrf_interface"][2]], [self.drive_data["apply_vrf_interface"][0]]]
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])

        self.init()

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][3]
        self.action_port = self.drive_data['action_port'][0]
        self.dn_action = self.drive_data['dn_action'][4]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][0]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][0]
        self.up_action = self.drive_data['up_action'][1]
        self.monitor_label = 'DATA'
        self.monitor_type = self.drive_data['monitor_type'][1]
        self.monitor_port = self.drive_data['monitor_port'][4]
        self.ip_monitor_ip = self.tb_para['ECVA-LAN2']
        self.dec_prio = 20
        self.default_prio = '128'

    def after(self):
        self.step.genInfo("Remove vrrp on appliance")
        self.spsessions[0].execute("no interface lan0 vrrp 11")
        self.spsessions[2].execute("no interface lan0 vrrp 11")

        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])


    def checkDownResults(self):
        up_prio = self.getVRRPstatus()
        if int(up_prio) == int(self.default_prio) - self.dec_prio:
            self.step.genStep('The default prio is %s, then now the current prio is %s, the prio is descreased to %s.'% (self.default_prio, up_prio, self.dec_prio))
            self.step.genStep('Decrease vrrp prio works well.')
        else:
            assert_true(False, "Decrease vrrp prio works failed.")

    def checkUpResults(self):
        down_prio = self.getVRRPstatus()
        if down_prio == self.default_prio:
            self.step.genStep('The default prio is %s, then now the current prio is %s, they are same.' % (self.default_prio, down_prio))
            self.step.genStep('VRRT prio restore.')
        else:
            assert_true(False, "VRRT prio restore failed.")

    def enableLocalSubnets(self):
        pass

    def before(self):
        #self.tgs_info[2]["tgsess"].execute("service network restart", timeout=50)
        self.step.genStep('Configure VRRP on appliance.')
        vrrp_cmds = ["interface lan0 vrrp 11 ip %s" % self.tb_para['VRRP_AB-IP'], "interface lan0 vrrp 11 version 2", "interface lan0 vrrp 11 admin up", "interface lan0 vrrp 11 timers advertise 1"
                     ,"interface lan0 vrrp 11 priority %s" % self.default_prio]

        for cmd in vrrp_cmds:
            self.spsessions[0].execute(cmd)
            self.spsessions[2].execute(cmd)

    def test_ipsla_ping_data_decreasevrrpprio_interval_30_vrf(self):
        self.systemVxoaIPSLAvrfTemp()
