import lab_credentials
import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_gms_cfd,
    pytest.mark.test_gms_19118
]
class TestTE781GMS19118(SystemVxoaTemp, TestCase):
    """
    VXOA-61433: TE-781 CFD Automation GMS-19118 Orch doesn't push Overlay configs (again) to an EdgeHA appliance when peer doesn't have IP
    author: rbaranwal
    """

    def setUp(self):
        self.base_init()
        self.spsessions = self.allspsessions
        self.appliances = self.drive_data['appliances']
        self.HA_appliances = self.drive_data['HA_appliances']
        self.HA_interfaces = self.drive_data['HA_interfaces']
        self.ol_tunnels = self.drive_data['ol_tunnels_gms_19118']
        self.ul_tunnels = self.drive_data['underlay_tunnels_gms_19118']
        self.tCli = TunnelsCli()

    def test_gms_19118(self):
        self.update_deployment_profile(sp=self.sps[0], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.dep_labels[0]])
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.dep_labels[4]])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True, interfaces=["wan0", "wan2"],
                                       labels=[self.dep_labels[0], self.dep_labels[4]])
        self.step.genStep("Configuring HA group for appliances %s %s" % (self.HA_appliances[0], self.HA_appliances[1]))
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1],
                           haint1=self.HA_interfaces[0],
                           haint2=self.HA_interfaces[1], hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100)

        self.enableSubnetSharingSps(self.sps)

        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1', '7'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sps[0], self.sps[1], self.sps[2]])
        #self.verifyTunnelsUpCount(self.allspsessions, max_tun=2, loops=60, passthroughinclude=False)
        time.sleep(60)
        alarm_flag = False
        resp = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_ACTIVE, {"nePks": ["0.NE"]})
        for alarm in resp:
            if alarm['description'] == 'Interfaces with no public IP exists: MPLS1':
                alarm_flag = True
                break
        assert_false(alarm_flag, "Alarm 'Interfaces with no public IP exists: MPLS1' not cleared on orchestrator")

        self.step.genStep("Verify overlay tunnels are up")
        for tunnel in self.ol_tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[2], tunnel), "Tunnel %s did not come up" % tunnel)
        self.step.genStep("Verify underlay tunnels are up")
        for tunnel in self.ul_tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[2], tunnel), "Tunnel %s did not come up" % tunnel)

        self.update_deployment_profile(sp=self.sps[0], all_update=False, nat_update=True, interfaces=["wan0"],
                                        nat_configs=["auto"])
        time.sleep(120)
        alarm_flag = False
        resp = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_ACTIVE, {"nePks": ["0.NE"]})
        for alarm in resp:
            if alarm['description'] == 'Interfaces with no public IP exists: MPLS1':
                alarm_flag = True
                break
        assert_true(alarm_flag, "Alarm 'Interfaces with no public IP exists: MPLS1' not raised on orchestrator")

        self.step.genStep("Verify overlay tunnels are up")
        for tunnel in self.ol_tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[2], tunnel), "Tunnel %s did not come up" % tunnel)
        self.step.genStep("Verify underlay tunnels are up")
        for tunnel in self.ul_tunnels[0:2]:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[2], tunnel), "Tunnel %s did not come up" % tunnel)
        self.update_deployment_profile(sp=self.sps[0], all_update=False, nat_update=True, interfaces=["wan0"],
                                       nat_configs=[None])
        time.sleep(120)

        alarm_flag = False
        resp = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_ACTIVE, {"nePks": ["0.NE"]})
        for alarm in resp:
            if alarm['description'] == 'Interfaces with no public IP exists: MPLS1':
                alarm_flag = True
                break
        assert_false(alarm_flag, "Alarm 'Interfaces with no public IP exists: MPLS1' not cleared on orchestrator")

        self.step.genStep("Verify overlay tunnels are up")
        for tunnel in self.ol_tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[2], tunnel), "Tunnel %s did not come up" % tunnel)
        self.step.genStep("Verify underlay tunnels are up")
        for tunnel in self.ul_tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[2], tunnel), "Tunnel %s did not come up" % tunnel)

    def enableSubnetSharingSps(self, sps=None, add_local_lan=True, add_local_wan=True, add_local_metric=0, rtmap_to_subshare="default_rtmap_to_subsh",
                                     add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        self.beyond90 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0386')))
        if self.beyond90:
            subnet_data = {"auto_subnet": {"self": True, "vrf": { "0" : {"add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                                                                         "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                                                                         "local_communities": local_communities, "local_asn_filter": local_asn_filter}}}}
        else:
            subnet_data = {"auto_subnet": {"add_local_lan": True, "add_local_wan": True,
                                           "add_local_metric": add_local_metric,
                                           "rtmap_to_subshare": "default_rtmap_to_subsh",
                                           "add_local_communities": add_local_communities,
                                           "local_communities": local_communities,
                                           "local_asn_filter": local_asn_filter}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

    def tearDown(self):
        self.deleteHAgroup()
        self.removeBIO()
