import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_01_vrf_ipv6_overlay_tunnels_with_icmpv4_traffic_reset_zbf_deny
]
class Test01VrfIPv6OverlayTunnelsWithIcmpv4TrafficResetZbfDeny(SystemVxoaVrfDHCPv6Temp, TestCase):
    """
    VXOA-62772: TE-937 IPv6 Overlay Tunnels with deny ZBF verify the ICMPV4 RESET after 60 seconds .
    Description: Flow should get reset after approx 60sec when ZBF Deny is applied..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Create the Security policy with Accept and Deny from the same zone.
        2.Change the deployment page to accept the ipv4 traffic.
        3.Build overlay tunnel.
        4.Verify the icmpv4 traffic via ipv6 tunnel.
        5.Verify the IPvr route exchanged over IPv6 tunnels.
        6.Apply Deny ZBF on the Appliances Lan side and Verify flow reset.
    """

    def setUp(self):
        self.init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.flow_ips = self.drive_data['flow_ipv4']
        self.tgs = self.drive_data['tgs']
        self.app_lan_ips = self.drive_data['app_lan_ips']
        #self.config_dhcpv6_on_appliance_wan1()
        self.flow_count = 1
        self.flow_index = 0
        self.rest = GmsRest()
        self.BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ["1"], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}


        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])



    def verify_ipv4_routes_learned(self, segment):
        segment_id = self.get_segment_id(segment)
        routes = applianceGetBySp(RestURL.VRF_SUBNETS3_ALL % segment_id,self.sps[0])
        logger.info(routes)
        for entry in routes['subnets']['entries']:
            if entry['state']['prefix'] == (lab_credentials.get('ip_2091') + '/24'):
                self.step.genInfo("IPv4 routes are learned via IPv6 UDP Tunnels")
                return True
        self.step.genInfo("IPv4 routes are not learned via IPv6 UDP Tunnels check the tunnels and configs")



    def test_01_vrf_ipv6_overlay_tunnels_with_icmpv4_traffic_reset_zbf_deny(self):

        self.config_ipv4_on_lan_interfaces()
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(120)
        #verfiy the ipv4 route exchange
        assert_true(self.verify_ipv4_routes_learned(self.red_segment))
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()
        self.configureSecpol(self.red_segment, self.deny_zone)
        self.step.genInfo("apply accept zone to lan interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False, zone_update=True,zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False,zone_update=True, zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        time.sleep(80)
        self.sendallTraffic(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],src=self.tgs[0], dst=self.tgs[1])

        expected_flow_details = [
                                {'section' : 'General',
                                 'sub_section' : 'Route',
                                 'flow_field' : 'Overlay',
                                 'value' : 'Catchall'
                                }]


        #verfiy flow details
        self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],port="0", sp=self.sps[0], multiple_details=True,
                         expected_flow_details=expected_flow_details)

        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)
        time.sleep(30)
        self.step.genInfo("apply deny zone to lan interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False,zone_update=True, zones=[self.deny_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False,zone_update=True, zones=[self.deny_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        time.sleep(120)
        self.sendallTraffic(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], src=self.tgs[0], dst=self.tgs[1])
        time.sleep(120)
        self.id1, self.seq = self.get_flow(netpk=self.netpk1,src=self.flow_ips[0], dst=self.flow_ips[1], protocol="icmp")
        self.step.genInfo("id %s " % self.id1)
        self.step.genInfo("seq %s " % self.seq)
        # updated scripts (VXOA-65957/VXOA - 58225)
        # VXOA-69598:Again adding on 8 n0v 2023 as for the
        # https://jira.example.com/wiki/spaces/VXOAP/pages/2795307349/Zone+Based+Firewall+Auto+Flow+Reset
        self.step.genInfo("verify the flow reset using uptime stats")
        time.sleep(90)
        self.verify_flow_reset(id=self.id1,seq=self.seq,netpk=self.netpk1)



    def tearDown(self):
        try:
            self.remove_ipv4_config_lan_intefaces()
            self.abortTraffic(only_source=True)
            self.removeBIO()
            self.remove_zones()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
