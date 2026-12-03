import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipsla,
    pytest.mark.test_20_ipv6_segmentation_vrrp_ipsla_on_v6_lan_interface_default_vrf_decrease_vrrp_priority
]
class Test_20_ipv6_segmentation_vrrp_ipsla_on_v6_lan_interface_default_vrf_decrease_vrrp_priority(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-: IPSLA on appliance with vrrp monitor are added for IPv6 interfaces
    Description:  IPv6 wan label and verify that the IPSLA rule is successfully created for that interface,
    and the monitor is up.
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure labels on v6 interface .
        2.configure VRRP on lan side on ecva/b.
        2.Configure IPSLA on appliance with vrrp monitor.
        2.verify that  IPSLA is up.

    """

    def setUp(self):
        self.init()
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.ecvb_wan0_ipv6 = self.tb_params["ECVB-WAN0-V6"]
        # self.mask = 24
        self.ifname = 'lan0'
        self.vrf=['ADMIN','CLIENT','Default']
        self.lan_ifname='lan0'
        self.srcSubnet = "::/0"
        self.destSubnet = "::/0"
        self.protocol = "icmp"
        self.destport = "0"
        self.targetPort = "0"
        # self.targetIp = self.tb_params["TGB1-ETH1-V6"]
        self.b_ne = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.label = "Data"
        self.label1 = "Voice"
        self.interfaces = [self.lan_ifname]
        self.sub_interfaces = [
            {"phy_interface": self.lan_ifname,
             "vrf": self.vrf[0],
             "label": self.label1 ,
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        self.mgr_port_monitor = "MGR_vrrp-monitor_21"
        self.opr_port_monitor = "OPR_vrrp-monitor_22"
        self.mgr_ip_monitor = None
        self.opr_ip_monitor = None
        self.mgr_vrrp_monitor = None
        self.opr_vrrp_monitor = None
        self.up_action = "def-alarm"
        self.dn_action = "alarm"
        self.attributes_type = None
        self.vrrp_lan1 = self.tb_params["vrrp_ipv6_addr"]
        self.sp_names = ['SQA-AUTO23-ECVA', 'SQA-AUTO23-ECVB']
        # VRRP Config
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan1,
                    "adv_timer": 1,
                    "priority": 130,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default",
                    "version": 3
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan1,
                    "adv_timer": 1,
                    "priority": 100,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvc_vrrp_by_default",
                    "version": 3
                }
            }
        }


    def test_20_ipv6_segmentation_vrrp_ipsla_on_v6_lan_interface_default_vrf_decrease_vrrp_priority(self):


        self.configVRRPByRest(exp_cfg=self.vrrp_cfg)

        #create ping
        self.step.genStep("Configure IP SLA on appliance.")

        self.spsessions[0].execute("ip-tracking action DN_ACTION_vrrp-prio_23 attributes type=vrrp-prio;port-name=lan0;dec=10")
        self.spsessions[0].execute("ip-tracking action UP_ACTION_vrrp-prio_24 attributes type=vrrp-prio;port-name=lan0;inc=10")
        self.spsessions[0].execute("ip-tracking manager MGR_vrrp-monitor_21 attributes operation=OPR_vrrp-monitor_22;up-action=UP_ACTION_vrrp-prio_24;dn-action=DN_ACTION_vrrp-prio_23;interval=30")
        self.spsessions[0].execute("ip-tracking manager MGR_vrrp-monitor_21 label-id 0")
        self.spsessions[0].execute("ip-tracking operation OPR_vrrp-monitor_22 attributes type=vrrp-monitor;port-name=lan0")
        self.step.genStep("verify ipsla rules generated")
        self.checkIPSLAStateUp()
        self.step.genStep("Verify the IPSLA Down action by shutdown the lan0 interface")
        self.spsessions[0].execute("interface lan0 shutdown")
        time.sleep(90)
        self.checkIPSLAStateDown()
        data_vrrp = self.spsessions[0].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 120" in data_vrrp)

        self.step.genStep("Verify the IPSLA Down action:Alram raised")
        assert_true(self.verifyAlarms(sp=self.sps[0]))

        self.step.genStep("Verify the IPSLA up action by un shutdown the lan0 interface")
        self.spsessions[0].execute("no interface lan0 shutdown")

        time.sleep(160)
        data_vrrp = self.spsessions[0].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 130" in data_vrrp)

        self.step.genStep("Verify the IPSLA Down action:Alram cleared")
        assert_false(self.verifyAlarms(sp=self.sps[0]))
        self.checkIPSLAStateUp()


    def tearDown(self):
        try:
            self.deleteVRRPByRest()
            self.spsessions[0].execute("no interface lan0 shutdown")
            self.restore_deployment(sp=self.sps[0])

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:

            self.deleteIPSLARule()





