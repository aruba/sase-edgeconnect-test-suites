import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp



pytestmark = [
    pytest.mark.system_test_vxoa_IPv6_TE,
    pytest.mark.test_IPv6_loopback_interfaces_te
]
class TestIPv6LoopbackInterfaceDefects(SystemVxoaDHCPv6Temp,TestCase):
    """
    VXOA-62846: VXOA-61419 VXOA-62247 VXOA-61827 TE-974 IPv6 Overlay Tunnels with loopback route exchange between sites.
    Description: verify loopback route exchange.
    Supported Version: <redacted-ip>+ and <redacted-ip> for VXOA-62247.
    author: Jkumar

    steps:
        1. Create Overlay with IPv6 tunnels.
        2. Create loopback on the ecvb.
        3. Verify the loopback route on evca/ shutdown the route and verfiy route on evca.
        4. Create and assign Zone and verfiy the learnt route.
        5. Verfiy that CLI show command should not show old IPv6 address.
    """

    def setUp(self):
        self.init()
        self.BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ["1"], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}



    def verify_ipv6_loopback_routes_learned(self,lopbackip=None):
        routes = applianceGetBySp(RestURL.SUBNETS3_ALL,self.sps[0])
        logger.info(routes)
        for entry in routes['subnets']['entries']:
            if entry['state']['prefix'] == lopbackip+"/128":
                self.step.genInfo("IPv6 loopback routes are learned via IPv6 UDP Tunnels")
                return True
        return False


    def verify_ipv6_loopback_routes_learned_zone(self,zone =0,lopbackip = None):
        routes = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[0])
        logger.info(routes)
        for entry in routes['subnets']['entries']:
            if entry['state']['prefix'] == lopbackip+"/128" and entry['state']['zone_id'] == str(zone):
                self.step.genInfo("IPv6 loopback routes Zone are learned via IPv6 UDP Tunnels")
                return True
        return False

    def test_IPv6_loopback_interfaces_te(self):
        loopbackip = (lab_credentials.get('ip6_0221'))
        self.step.genInfo("Creating loopback interface on ECVB")
        self.addv6loopback(sp=self.sps[1], interface="lo0", ip=loopbackip, mask=128, label="", zone=0)
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(60)
        self.step.genInfo("Verfiying loopback route on ECVA")
        assert_true(self.verify_ipv6_loopback_routes_learned(lopbackip=loopbackip),"IPv6 loopback routes are not learned via IPv6 UDP Tunnels")
        self.step.genInfo("shutdown the lo interface on ECVB and Verfiy that there is no published route on ECVA")
        self.addv6loopback(sp=self.sps[1], interface="lo0", ip=loopbackip, mask=128, label="", zone=0,admin_status = False)
        time.sleep(60)
        assert_false(self.verify_ipv6_loopback_routes_learned(lopbackip=loopbackip),"IPv6 loopback routes are learned via IPv6 UDP Tunnels")
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()
        self.addv6loopback(sp=self.sps[1], interface="lo0", ip=loopbackip, mask=128, label="", zone=1,
                           admin_status=True)
        time.sleep(30)
        assert_true(self.verify_ipv6_loopback_routes_learned_zone(zone=1,lopbackip=loopbackip),"IPv6 loopback routes Zones are not learned via IPv6 UDP Tunnels")
        self.step.genInfo("VXOA-61827 Create another loopback interface with zone and verfiy leraned route on other ecva")
        loopbackip1 = (lab_credentials.get('ip6_0213'))
        self.addv6loopback(sp=self.sps[1], interface="lo1", ip=loopbackip1, mask=128, label="", zone=1,
                           admin_status=True)
        time.sleep(30)
        assert_true(self.verify_ipv6_loopback_routes_learned_zone(zone=1,lopbackip=loopbackip1),"IPv6 loopback routes Zones are not learned via IPv6 UDP Tunnels")
        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0422'))):
            self.step.genInfo("VXOA-62247 Change the loopback1 ip and check the CLI for the correct ip and not previous IPv6 address")
            loopbackip2 = (lab_credentials.get('ip6_0214'))
            self.addv6loopback(sp=self.sps[1], interface="lo1", ip=loopbackip2, mask=128, label="", zone=1,
                               admin_status=True)
            time.sleep(90)
            #excute show interface lo1 and verfiy it should not contain <redacted-ip> ip
            response = self.spsessions[1].execute("show interface lo1")
            time.sleep(10)
            assert_true(loopbackip1 not in response,"old ip still present in show interface")


    def tearDown(self):
        try:
            applianceRestDelete(RestURL.LOOPBACK+"/lo0", self.sps[1])
            applianceRestDelete(RestURL.LOOPBACK + "/lo1", self.sps[1])
            self.removeBIO()
            self.remove_zones()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


