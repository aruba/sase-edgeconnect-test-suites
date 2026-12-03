import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp



pytestmark = [
    pytest.mark.system_test_vxoa_IPv6_TE,
    pytest.mark.test_03_TE_961_VXOA_62022
]
class TestZoneInfoOnHubSpokeVXOA62022(SystemVxoaDHCPv6Temp,TestCase):
    """
    VXOA: TE-961 VXOA-62022 Zone information getting published from HUB to spoke only after IPSEC flapping between HUB and Spoken
    Description: Zone info should be published from spoke to HUB to spoke.
    Supported Version: <redacted-ip>/<redacted-ip>/<redacted-ip>
    author: Jkumar
    topology: ecvc(spoke)=====ecva(hub)====ecvb(spoke)
    steps:
        1. Create Overlay with IPv6 tunnels and create zone.
        2. Create zone and it the lan side of ecvb.
        3. Verify on ecvc the route info of the ecvb route with zone.
        4. toggle zone on ecvb.
        5. verify on ecvc for new zone.
        6. clean up zone.overlay and deploymetn changes.
    """

    def setUp(self):
        self.init()
        self.ecvb_lan_subnet= self.drive_data['ecvb_lan_subnet'][0]
        self.BIO = "hub_spoke"
        self.a_ne = self.nepk1
        self.BIOdetail = {'name': self.BIO,
                          'wanPorts': {"primary": ['1', '6'], "backup": []},
                          "topology": {"topologyType": 2, "hubs": [self.nepk1], "useRegions": False},
                          'boostTraffic': True,
                          'zoneId': 0,
                          "trafficClass": "2",
                          'overlayFallbackOption': '1',
                          'internetPolicy': {
                              "policyList": ["backhaul_via_overlay", "local_breakout"],
                              "localBreakout": {"primary": ["2"], "backup": []}},
                              "match": {
                                  "overlayAcl": "{\"data\":{\"Overlay_hub_spoke\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
                              }}

    def change_deployment_of_appliance(self):
        self.step.genInfo("change_deployment_of_appliance")
        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(app1_deployment)
        app1_deployment["modeIfs"][3]["applianceIPs"][0]['lanSide'] = False
        app1_deployment["modeIfs"][3]["applianceIPs"][0]['wanSide'] = True
        app1_deployment["modeIfs"][3]["applianceIPs"][0]['label'] = '6'
        app1_deployment["modeIfs"][3]["applianceIPs"][0]['wanNexthop'] = (lab_credentials.get('ip6_0881'))
        app1_deployment["modeIfs"][3]["applianceIPs"][0]['maxBW'] = {'outbound': 4000}
        app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.deep_app2_deployment = copy.deepcopy(app2_deployment)
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['lanSide'] = False
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['wanSide'] = True
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['label'] = '6'
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['wanNexthop'] = (lab_credentials.get('ip6_0879'))
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['maxBW'] = {'outbound': 4000}
        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, app2_deployment, self.sps[2])
        time.sleep(180)

    def revert_deployment_changes_of_appliance(self):
        self.step.genInfo("revert_deployment_changes_of_appliance")
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app1_deployment, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[2])
        time.sleep(120)

    def verfiy_routes_with_zone(self,zone, sp=None):
        if sp is None:
            sp = self.sps[2]

        self.step.genInfo("IP route for subnet %s with zone-id %s should be present in routes" % (self.ecvb_lan_subnet,zone))
        routes = applianceGetBySp(RestURL.SUBNETS3_ALL, sp)
        logger.info(routes)
        for entry in routes['subnets']['entries']:
            if str(zone) == entry['state']['zone_id'] and entry['state']['prefix'] == self.ecvb_lan_subnet:
                self.step.genInfo("zone with correct route present")
                return True
        self.step.genInfo("zone with correct route not present")
        return False


    def test_03_TE_961_VXOA_62022(self):
        self.change_deployment_of_appliance()
        self.create_zones()
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO, sps=self.sps)
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.a_ne,
                           post_data={"id": self.a_ne, "networkRole": 1})
        time.sleep(90)
        zone_id = self.get_zone_id_from_sp(self.sps[1], zone_name=self.all_zones[0])
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, zone_update=True, zones=[self.all_zones[0]], interfaces=["lan0"])
        time.sleep(60)
        assert_true(self.verfiy_routes_with_zone(zone_id))
        zone_id = self.get_zone_id_from_sp(self.sps[1], zone_name=self.dep_zones[0])
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, zone_update=True, zones=[self.dep_zones[0]], interfaces=["lan0"])
        time.sleep(60)
        assert_true(self.verfiy_routes_with_zone(zone_id))
        zone_id = self.get_zone_id_from_sp(self.sps[1], zone_name=self.all_zones[1])
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, zone_update=True, zones=[self.all_zones[1]], interfaces=["lan0"])
        time.sleep(60)
        assert_true(self.verfiy_routes_with_zone(zone_id))


    def tearDown(self):
        try:
            self.removeBIO()
            self.remove_zones()
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.a_ne,
                               post_data={"id": self.a_ne, "networkRole": 0})
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.revert_deployment_changes_of_appliance()
