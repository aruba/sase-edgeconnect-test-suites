import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipsla,
    pytest.mark.test_05_ipv6_segmentation_interface_ipsla_on_v4_v6_intf_lan_label_non_default_vrf
]
class Test_05_ipv6_segmentation_interface_ipsla_on_v4_v6_intf_lan_label_non_default_vrf(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
     VXOA-: IPSLA on appliance with port monitor are added for IPv6 interfaces
    Description:  IPv6 wan label and verify that the IPSLA rule is successfully created for that interface,
    and the monitor is up.
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure labels on v6 interface .
        2.Configure IPSLA on appliance with port monitor.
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
        self.wan_ifname='wan0'
        self.srcSubnet = "::/0"
        self.destSubnet = "::/0"
        self.protocol = "icmp"
        self.destport = "0"
        self.targetPort = "0"
        self.targetIp = self.tb_params["TGB1-ETH1-V6"]
        self.b_ne = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.label = "Voice"
        self.label1 = "Data"
        self.interfaces = [self.ifname]
        self.sub_interfaces = [
            {"phy_interface": self.ifname,
             "vrf": self.vrf[0],
             "label": self.label1 ,
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        self.mgr_port_monitor = "MGR_port-monitor_5"
        self.opr_port_monitor = "OPR_port-monitor_6"
        self.mgr_ip_monitor = None
        self.opr_ip_monitor = None
        self.mgr_vrrp_monitor = None
        self.opr_vrrp_monitor = None
        self.up_action = "def-alarm"
        self.dn_action = "alarm"



    def test_05_ipv6_segmentation_interface_ipsla_on_v4_v6_intf_lan_label_non_default_vrf(self):

        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,vrfs=[self.vrf[0]],
                                           interfaces=[self.interfaces[0]], label_update=True, labels=[self.label])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,sub_int_update=True,
                                        sub_interfaces=self.sub_interfaces,vrfs=[self.vrf[0]],
                                           interfaces=[self.interfaces[0]], label_update=True, labels=[self.label1])
        time.sleep(60)
        self.step.genStep("Configure IP SLA on appliance.")
        self.spsessions[0].execute("ip-tracking manager MGR_port-monitor_5 attributes operation=OPR_port-monitor_6;up-action=def-alarm;dn-action=alarm;interval=30")
        self.spsessions[0].execute("ip-tracking manager MGR_port-monitor_5 label-id 1")
        self.spsessions[0].execute("ip-tracking operation OPR_port-monitor_6 attributes type=port-monitor;port-label=4")

        self.spsessions[0].execute(
           " ip-tracking manager MGR_port-monitor_8 attributes operation=OPR_port-monitor_9;up-action=def-alarm;dn-action=alarm;interval=30")
        self.spsessions[0].execute("ip-tracking manager MGR_port-monitor_8 label-id 1")
        self.spsessions[0].execute("ip-tracking operation OPR_port-monitor_9 attributes type=port-monitor;port-label=5")
        time.sleep(60)
        self.step.genStep("verify ipsla rules generated bt BIO")
        self.checkIPSLAStateUp()

        self.step.genStep("Verify the IPSLA Down action by shutdown the lan0 interface")
        self.spsessions[0].execute("interface lan0 shutdown")
        time.sleep(30)
        self.checkIPSLAStateDown()

        self.step.genStep("Verify the IPSLA Down action:Alram raised")
        assert_true(self.verifyAlarms(sp=self.sps[0]))


        self.step.genStep("Verify the IPSLA up action by shutdown the lan0 interface")
        self.spsessions[0].execute("no interface lan0 shutdown")

        time.sleep(30)

        self.step.genStep("Verify the IPSLA Down action:Alram cleared")
        assert_false(self.verifyAlarms(sp=self.sps[0]))
        self.checkIPSLAStateUp()

    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface lan0 shutdown")
            self.restore_deployment(sp=self.sps[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.deleteIPSLARule()
            self.mgr_port_monitor = "MGR_port-monitor_8"
            self.opr_port_monitor = "OPR_port-monitor_9"
            self.deleteIPSLARule()
    def deleteIPSLARule(self):
        sess = self.spsessions[0]
        if self.mgr_port_monitor:
            mgr_monitor = self.mgr_port_monitor
            opr_monitor = self.opr_port_monitor
        elif self.mgr_ip_monitor:
            mgr_monitor = self.mgr_ip_monitor
            opr_monitor = self.opr_ip_monitor
        else:
            mgr_monitor = self.mgr_vrrp_monitor
            opr_monitor = self.opr_vrrp_monitor

        self.step.genStep('Delete IP SLA on appliance')
        sess.execute('no ip-tracking action %s' % self.dn_action)
        if self.attributes_type == 'tun-up':
            sess.execute('no ip-tracking action %s' % self.up_action)
        if self.up_action == 'UP_ACTION_tun-up_6':
            sess.execute('no ip-tracking action %s' % self.up_action)
        sess.execute('no ip-tracking manager %s' % mgr_monitor)
        sess.execute('no ip-tracking operation %s' % opr_monitor)
        time.sleep(10)




