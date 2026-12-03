import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipsla,
    pytest.mark.test_09_ipv6_segmentation_ping_ipsla_on_v6_intf_lan_label_nondefault_vrf
]
class Test_09_ipv6_segmentation_ping_ipsla_on_v6_intf_lan_label_nondefault_vrf(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-: IPSLA on appliance with ping monitor are added for IPv6 interfaces
    Description:  IPv6 wan label and verify that the IPSLA rule is successfully created for that interface,
    and the monitor is up.
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure labels on v6 interface .
        2.Configure IPSLA on appliance with ping monitor.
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

        wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        self.src_wanem_name = wanems[0]['name']
        self.flow_ips = [self.tb_params["WANEM0-ETH2-V6"]]
        self.vrf=['ADMIN','CLIENT','Default']
        self.wan_ifname='wan1'
        self.srcSubnet = ("::/0")
        self.destSubnet = ("::/0")
        self.protocol = "icmp"
        self.destport = "0"
        self.targetPort = "0"
        self.targetIp = self.tb_params["TGB1-ETH1-V6"]
        self.b_ne = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.label = "Data"
        self.label1 = "Voice"
        self.interfaces = [self.ifname]
        self.sub_interfaces = [
            {"phy_interface": self.ifname,
             "vrf": self.vrf[0],
             "label": self.label1 ,
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        self.mgr_port_monitor = "MGR_ip-monitor_14"
        self.opr_port_monitor = "OPR_ip-monitor_15"
        self.mgr_ip_monitor = None
        self.opr_ip_monitor = None
        self.mgr_vrrp_monitor = None
        self.opr_vrrp_monitor = None
        self.up_action = "def-alarm"
        self.dn_action = "alarm"
        self.attributes_type = None



    def test_09_ipv6_segmentation_ping_ipsla_on_v6_intf_lan_label_nondefault_vrf(self):

        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,only_vrf_update=True,vrfs=[self.vrf[0]],
                                           interfaces=[self.interfaces[0]])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, sub_int_update=True,only_vrf_update=True,
                                           sub_interfaces=self.sub_interfaces, vrfs=[self.vrf[0]],
                                           interfaces=[self.interfaces[0]])

        self.step.genStep("Configure IP SLA on appliance.")

        self.spsessions[0].execute(
           "ip-tracking manager MGR_ip-monitor_14 attributes operation=OPR_ip-monitor_15;up-action=def-alarm;dn-action=alarm;interval=30")
        self.spsessions[0].execute("ip-tracking manager MGR_ip-monitor_14 label-id 1")
        self.spsessions[0].execute("ip-tracking operation OPR_ip-monitor_15 attributes type=ip-monitor;ip-monitor-ip=<redacted-ip>;ka=3;up-thresh=3;dn-thresh=30;"
                                   "sample-int=300;loss-up-thresh=0;loss-dn-thresh=0;rtt-up-thresh=0;rtt-dn-thresh=0;port-label=4;metric-combination=metric-or;force-dns=false")
        time.sleep(60)
        self.step.genStep("verify ipsla rules generated")
        self.checkIPSLAStateUp()



    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface lan0 shutdown")
            self.restore_deployment(sp=self.sps[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.deleteIPSLARule()






