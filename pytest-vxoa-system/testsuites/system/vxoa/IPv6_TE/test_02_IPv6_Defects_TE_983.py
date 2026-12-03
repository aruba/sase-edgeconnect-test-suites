import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp



pytestmark = [
    pytest.mark.system_test_vxoa_IPv6_TE,
    pytest.mark.test_02_IPv6_te_983
]
class TestIPv6TE983(SystemVxoaDHCPv6Temp,TestCase):
    """
    VXOA-62906: TE-983 VXOA-62556 Tunnel D crashes with IPV4 and IPV6 IPSEC UDP Tunnels and IPV6 route table acceptance / validation
    Description: No crash when wan0 interface changed from ipv4 to ipv6 with tunnels.
    Supported Version: <redacted-ip>/<redacted-ip>/<redacted-ip>
    author: Jkumar

    steps:
        1. Create Overlay with IPv6 tunnels.
        2. Change the wan0 to ipv4.
        3. Verify the tunnels status and routes page for removed ips.
        4. Revert the changes in step 2 .
        5. Check for crash.
        6. Verify the tunnels status and routes page for removed ips.
    """

    def setUp(self):
        self.init()
        self.app_wan0_ips = self.drive_data['app_wan0_ips']
        self.app_wan0_nexthop_ips= self.drive_data['app_wan0_nexthop_ips']
        self.sp1_wan0_ipv6 = (lab_credentials.get('ip6_0859') + "/64")
        self.sp1_wan0_ipv4 = (lab_credentials.get('ip_2084') + "/64")
        self.BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ["1"], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

    def change_ipv6_to_ipv4_on_wan0_interface_of_appliance(self):
        self.step.genInfo("change_ipv6_to_ipv4_on_wan0_interface_of_appliance")
        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(app1_deployment)
        app1_deployment["modeIfs"][1]["applianceIPs"][0]['mask'] = 24
        app1_deployment["modeIfs"][1]["applianceIPs"][0]['ip'] = self.app_wan0_ips[0]
        app1_deployment["modeIfs"][1]["applianceIPs"][0]['wanNexthop'] = self.app_wan0_nexthop_ips[0]
        app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(app2_deployment)
        app2_deployment["modeIfs"][1]["applianceIPs"][0]['mask'] = 24
        app2_deployment["modeIfs"][1]["applianceIPs"][0]['ip'] = self.app_wan0_ips[1]
        app2_deployment["modeIfs"][1]["applianceIPs"][0]['wanNexthop'] = self.app_wan0_nexthop_ips[1]
        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, app2_deployment, self.sps[1])
        time.sleep(180)

    def change_ipv4_to_ipv6_on_wan0_interface_of_appliance(self):
        self.step.genInfo("change_ipv4_to_ipv6_on_wan0_interface_of_appliance")
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app1_deployment, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[1])
        time.sleep(120)

    def verfiy_routes_page_for_removed_ips(self,ip=None,sp=None):
        if sp is None:
            sp = self.sps[0]
        if ip:
            self.step.genInfo("IP route for subnet %s should not be present in routes" % ip)
            routes = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)
            logger.info(routes)
            for entry in routes['subnets']['entries']:
                if ip in entry['state']['prefix']:
                    self.step.genInfo("old ip is still present")
                    return False
            return True
        else:
            self.step.genInfo("provide ip to verfiy")
            return False



    def test_02_ipv6_te_983(self):
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(60)
        #verfiy the Tunnels are up
        self.check_tunnel_status(sp=self.sps[0])
        self.check_tunnel_status(sp=self.sps[1])
        #change the wan0 interface to ipv4 on both appliances
        self.change_ipv6_to_ipv4_on_wan0_interface_of_appliance()
        self.check_tunnel_status(sp=self.sps[0])
        self.check_tunnel_status(sp=self.sps[1])

        #verfiy the route page couldn't contain ipv6 routes of the prevoius ipv6 wan interfaces
        assert_true(self.verfiy_routes_page_for_removed_ips(ip = self.sp1_wan0_ipv6))
        # verfiy the Tunnels are up and no crash happen
        # revert the changes and check the tunnels
        self.change_ipv4_to_ipv6_on_wan0_interface_of_appliance()
        self.check_tunnel_status(sp=self.sps[1])
        assert_true(self.verfiy_routes_page_for_removed_ips(ip=self.sp1_wan0_ipv4))


    def tearDown(self):
        try:
            self.change_ipv4_to_ipv6_on_wan0_interface_of_appliance()
            self.removeBIO()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


