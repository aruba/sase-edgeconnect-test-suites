import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipsla,
    pytest.mark.test_01_ipv6_segmentation_ipsla_on_v4_v6_intf_label_local_breakout
]
class Test_01_ipv6_segmentation_ipf_icmp_fw_mode_stateful_default_to_nondefault(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-: IPSLA rules are added for both IPv4 and IPv6 interfaces
    Description: Add both IPv4 and IPv6 labels on ‘Breakout locally using these interfaces’ option.
     For dual stack network, verify that IPSLA rules are added for both IPv4 and IPv6 interfaces
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure BIO with the labels on v6 interface.
        2.verify that default IPSLA is up.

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
        self.srcSubnet = "::/0"
        self.destSubnet = "::/0"
        self.protocol = "icmp"
        self.destport = "0"
        self.targetPort = "0"
        self.targetIp = self.tb_params["TGB1-ETH1-V6"]
        self.b_ne = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.label = "INET1"
        self.label1 = "INET2"
        self.interfaces = [self.wan_ifname]
        self.sub_interfaces = [
            {"phy_interface": self.wan_ifname,
             "vrf": "Default",
             "label": self.label1 ,
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]



    def test_01_ipv6_segmentation_ipsla_on_v4_v6_intf_label_local_breakout(self):

        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,fwmode_update=True,fwmodes=["StatefulSNAT"],
                                           interfaces=[self.interfaces[0]], label_update=True, labels=[self.label])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces,
                                           interfaces=[self.interfaces[0]], label_update=True, labels=[self.label1])
        time.sleep(60)
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": [ "local_breakout","backhaul_via_overlay"],
                                             "localBreakout": {"primary": [ "2","6"], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(60)
        self.step.genStep("verify ipsla rules generated bt BIO")
        self.check_ipsla_state()




    def tearDown(self):
        try:
            self.restore_deployment(sp=self.sps[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeBIO()
            # self.abortTraffic(only_source=True)




