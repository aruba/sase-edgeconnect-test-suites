import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp



pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_03_vrf_ipv6_overlay_tunnels_with_tcpv4_traffic_reset_zbf_deny
]
class Test03VrfIPv6OverlayTunnelsWithTcpv4TrafficResetZbfDeny(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    VXOA-62774: TE-937 IPv6 Overlay Tunnels with deny ZBF verify the TCPv4 RESET after 60 seconds .
    Description: Flow should get reset after approx 47sec when ZBF Deny is applied..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Create the Security policy with Accept and Deny from the same zone.
        2.Change the deployment page to accept the ipv4 traffic.
        3.Build overlay tunnel.
        4.Verify the TCPv4 traffic via ipv6 tunnel.
        5.Verify the IPv4 route exchanged over IPv6 tunnels.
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
        self.ports = self.drive_data["ports"]




    def test_03_vrf_ipv6_overlay_tunnels_with_tcpv4_traffic_reset_zbf_deny(self):
        self.step.genInfo("Change the deployment page to have ipv4 on lan interfaces on both appliances")
        self.config_ipv4_on_lan_interfaces()
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()
        self.configureSecpol(self.red_segment, self.deny_zone)
        self.step.genInfo("apply accept zone to lan interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False,zone_update=True, zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False,zone_update=True, zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        time.sleep(80)

        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],ping=False,src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        expected_flow_details = [
                                {'section' : 'General',
                                 'sub_section' : 'Route',
                                 'flow_field' : 'Overlay',
                                 'value' : 'Catchall'
                                },
                                {'section': 'General',
                                 'sub_section': 'Route',
                                 'flow_field': 'Protocol',
                                 'value': 'tcp'
                                 },
                                    {'section': 'General',
                                     'sub_section': 'Security',
                                     'flow_field': 'Action',
                                     'value': 'Allow'
                                     }
                                ]


        #verfiy flow details
        self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],port=self.ports[:1], sp=self.sps[0], multiple_details=True,
                         expected_flow_details=expected_flow_details)

        self.abortTraffic(only_source=True)
        time.sleep(30)

        self.step.genInfo("apply deny zone to lan interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False,zone_update=True, zones=[self.deny_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False,zone_update=True, zones=[self.deny_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        time.sleep(80)

        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],ping=False,src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        self.id1, self.seq = self.get_flow(netpk=self.netpk1,src=self.flow_ips[0], dst=self.flow_ips[1], protocol="tcp")
        self.step.genInfo("id %s " % self.id1)
        self.step.genInfo("seq %s " % self.seq)
        # updated scripts(VXOA - 65957 / VXOA - 58225)
        # VXOA-69598:again adding on 8 n0v 2023 as for the
        # https://jira.example.com/wiki/spaces/VXOAP/pages/2795307349/Zone+Based+Firewall+Auto+Flow+Reset
        self.step.genInfo("verify the flow reset using uptime stats")
        time.sleep(47)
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

