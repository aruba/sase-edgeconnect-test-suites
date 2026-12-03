import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_zbf,
    pytest.mark.test_11_ipv6_overlay_tunnels_with_vlan_on_wan_zbf
]
class Test11IPv6ZBF(SystemVxoaDHCPv6Temp,TestCase):
    """
    VXOA-62781: TE-937 IPv6 Overlay Tunnels with Allow/Deny intra/inter ZBF, verify the ipv6 traffic between sites with VLAN Interface on the WAN
    Description: verify the ipv4 traffic between sites..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1. Create Zones.
        2.Create the Security policy to allow intra/inter zone traffic.
        3.Build overlay tunnel.
        4.Verify the TCP/UDP/ICMP traffic via ipv6 tunnel.
    """

    def setUp(self):
        self.init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.flow_ips = self.drive_data['flow_ipv6']
        self.tgs = self.drive_data['tgs']
        #self.app_lan_ips = self.drive_data['app_lan_ips']
        self.flow_count = 1
        self.flow_index = 0
        self.rest = GmsRest()
        self.BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ["1"], "backup": ["7"]},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}


        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.ports = self.drive_data["ports"]
        tgs = createSpecificTgInfos(self.tgs, 'full')
        self.src_tg = tgs[0]['tgsess']
        self.dst_tg = tgs[1]['tgsess']
        self.wanemsession = createWanemCliSession()
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)

    def configVlanOnWanem(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on wanem.")
        commands1 = self.drive_data["wanem_eth2_sub_int"]
        list(map(lambda x: self.wanemsession.execute(x),commands1))
        commands2 =self.drive_data["wanem_eth4_sub_int"]
        list(map(lambda x: self.wanemsession.execute(x), commands2))

    def removeVlanOnWanem(self):
        self.step.genStep("remove vlan config on wanem")
        commands1 = self.drive_data["remove_wanem_sub_int"]
        list(map(lambda x: self.wanemsession.execute(x), commands1))

    def test_11_ipv6_overlay_tunnels_with_vlan_on_wan_zbf(self):
        self.step.genInfo("overlay_tunnels_with_ipv6_intra_inter_zone_traffic")
        self.configVlanOnWanem()
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()
        all_zones = applianceGetBySp(RestURL.ALL_ZONES, self.sps[0])
        zone_ids = []
        for zone in self.all_zones:
            if zone == "Default":
                zone_ids.append(0)
            else:
                for zone_id, zone_data in list(all_zones.items()):
                    if zone == zone_data["name"]:
                        zone_ids.append(zone_id)
                        break
        self.step.genInfo("apply accept zone to lan interfaces")

        self.configureSubInterfaceFromAppliancev6(sp=self.sps[0], json_data=self.app1_deployment, interface_name="wan0",wanNexthop=(lab_credentials.get('ip6_0085')),
                                                  vlan_ip=(lab_credentials.get('ip6_0086')),vlan_id=100,label = 2,
                                                  zone_id=zone_ids[0])
        self.configureSubInterfaceFromAppliancev6(sp=self.sps[1], json_data=self.app2_deployment, interface_name="wan0",
                                                  vlan_ip=(lab_credentials.get('ip6_0190')),wanNexthop=(lab_credentials.get('ip6_0189')),label = 2,
                                                  vlan_id=400,zone_id=zone_ids[1])
        time.sleep(60)
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.step.genInfo("send traffic and verfiy flow btw ecva/ecvb")
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],
                            udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

    def tearDown(self):
        try:
            self.abortv6Traffic()
            self.resetFlows(spsessions=self.spsessions)
            self.removeBIO()
            self.remove_zones()
            #self.removeVlanSubInterfaces()
            self.removeVlanOnWanem()
            time.sleep(90)
            self.step.genInfo("Restore Default config on ECVA/B")
            appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app1_deployment, self.sps[0])
            appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[1])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        
