import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_00_dns_proxy_perf_setup
]
class Test00DnsProxyPerformanceSetup(SystemVxoaVRFTemp,TestCase, FlowsHelpers):
    """
    Steps:
        1. Add Overlays: Catchall
        2. Apply Overlay
        3. Configure loopback interface on ECVC
        4. Configure Dns Proxy on ECVC
        5. Add static route on server TGa2 pointing to loopback ip via eth1
        6. Enable Vrf & add the segments

    Jira Id :-- VXOA-81157
    author: vikas
    Category/group:DNS Proxy
    Feature:DNS Proxy
    CFD: TE-1432
    Supported version: <redacted-ip>
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.catchall = self.drive_data['overlays'][0]
        self.loopbackint = self.drive_data['loopbacks'][0]
        loopbackipmask = self.drive_data['loopbacks'][1]
        self.loopbackip = loopbackipmask.split("/")[0]
        self.loopbackmask = loopbackipmask.split("/")[1]
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.apply_overlays = {self.catchall: None}
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_used = self.drive_data['tgs']
        self.tg_sessions = createSpecificTgInfos(self.tg_used, 'full')
        self.segment_name = self.drive_data['segments']

    def test_00_dns_proxy_perf_setup(self):

        self.step.genStep("Add Overlays: %s" % self.catchall)
        self.addOverlays()

        self.step.genStep("Apply Overlay")
        self. applyOverlays()
        
        self.step.genStep("Enable Vrf & add the segments")
        self.enable_vrf()
        self.add_segments(segments=self.segment_name)

        self.step.genStep("configure loopback for Default Segment & Red Segment")
        self.addloopback(sps=self.sps[2])
        vrf_id = self.get_segment_id(segment=self.segment_name[0])
        zone_id = self.get_zone_id_vrf(segment_name=self.segment_name[0], zone_name="Default")
        self.addloopback(sps=self.sps[2], interface=self.drive_data['loopbacks'][2], ip=self.drive_data['loopbacks'][
            3],vrf_id=int(vrf_id),zone=zone_id)

        self.step.genStep("Configure Dns Proxy on ECVC for Default Segment")
        self.config_dns_proxy(sps=self.sps[2],server_ip=self.tb_params['TG1_DPIP'])
        seg_id = self.get_segment_id(segment=self.segment_name[0])
        self.config_dns_proxy(sps=self.sps[2], server_ip=self.tb_params['TG1_DPIP'],
                                          loopbackint=self.drive_data['loopbacks'][2], segment=seg_id)

        self.step.genStep("Add static route on server TGa2 pointing to loopback ip via eth1")
        self.tg_sessions[1]['tgsess'].execute(f"ip route add {self.loopbackip}/{self.loopbackmask} via "
                                              f"{self.tb_params['ecva-lan2-ip']} dev eth1")
        self.tg_sessions[1]['tgsess'].execute(f"ip route add {self.drive_data['loopbacks'][3]}/{self.loopbackmask} via "
                                              f"{self.tb_params['ecva-lan2-ip']} dev eth1")

        self.step.genStep("Configure the inbound and outbound bandwidth on the ecva and ecvc appliance interfaces")
        self.spsessions[0].execute(f"system router rtr2 ip {self.tb_params['SP1_APPIP']} inbound-max-bw 400000")
        self.spsessions[0].execute(f"system router rtr2 ip {self.tb_params['SP1_APPIP']} outbound-max-bw 400000")
        self.spsessions[0].execute(f"system router rtr3 ip {self.tb_params['SP1_WAN1_IP']} inbound-max-bw 400000")
        self.spsessions[0].execute(f"system router rtr3 ip {self.tb_params['SP1_WAN1_IP']} outbound-max-bw 400000")
        self.spsessions[0].execute(f"shaper outbound wan max-bandwidth 800000")
        self.spsessions[0].execute(f"shaper inbound wan max-bandwidth 800000")

        self.spsessions[2].execute(f"system router rtr2 ip {self.tb_params['SP3_APPIP']} inbound-max-bw 400000")
        self.spsessions[2].execute(f"system router rtr2 ip {self.tb_params['SP3_APPIP']} outbound-max-bw 400000")
        self.spsessions[2].execute(f"system router rtr3 ip {self.tb_params['SP3_WAN1_IP']} inbound-max-bw 400000")
        self.spsessions[2].execute(f"system router rtr3 ip {self.tb_params['SP3_WAN1_IP']} outbound-max-bw 400000")
        self.spsessions[2].execute(f"shaper outbound wan max-bandwidth 800000")
        self.spsessions[2].execute(f"shaper inbound wan max-bandwidth 800000")


    def addOverlays(self):
        ol_catchall = {'name': self.catchall,
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(ol_catchall)

    def applyOverlays(self):
        """
        Apply overlays to appliances
        """
        overlays = self.gmsrest.getOverlays()
        for ol, nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x['name'] == ol][0]['id']
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i, ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x['hostName'].lower().endswith(ne)][0]['id']
            self.gmsrest.addApplyOverlays(nepk=nepk, overlayid=id)

    def addloopback(self, sps=None, interface=None, ip=None, mask=None, label="",vrf_id=0, zone=0):
        if interface is None:
            interface = self.loopbackint
        if ip is None:
            ip = self.loopbackip
        if mask is None:
            mask = self.loopbackmask
        if sps is None:
            sps = self.sps
        loop_data = applianceGetBySp(RestURL.LOOPBACK, sps)
        loopback_data = {interface: {"admin": 'true', "ipaddr": ip, "nmask": mask, "label": label,"vrf_id":vrf_id,
                                     "zone": zone}}
        loop_data.update(loopback_data)
        appliancePostBySp(RestURL.LOOPBACK, loop_data, sps)

    def config_dns_proxy(self,sps=None,server_ip=None,loopbackint=None, segment='0'):
        if loopbackint is None:
            loopbackint = self.loopbackint
        data = {segment: {"enable": 'true', "interface": loopbackint, "profile": {"profile_A":
                                                                             {"servers": server_ip,
                                                                              "caching": "on"},
                                                                         "profile_B": {"servers": (lab_credentials.get('ip_0149')),
                                                                                       "caching": "on"}},
                      "domaingroup": {"group_A": {"domains": "*.hazza.net"}}, "map": {"map1": {"prio": {"10": {"match":
                                                                                                             "domain_group:group_A",
                                                                                                         "set": "profile_name:profile_A",
                                                                                                         "comment": ""},
                                                                                                  "65535": {
                                                                                                      "match": "any",
                                                                                                      "set":
                                                                                                          "profile_name:profile_B",
                                                                                                      "comment": ""}}}},
                      "active": "map1"}}

        self.step.genInfo("DNS Proxy Post_data : %s" % data)
        dns_data = applianceGetBySp(tail_url=RestURL.DNS_PROXY, sp=sps)
        dns_data.update(data)
        appliancePostBySp(tail_url=RestURL.DNS_PROXY, sp=sps, data=dns_data)

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
