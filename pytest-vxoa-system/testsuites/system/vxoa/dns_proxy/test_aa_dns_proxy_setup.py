import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy,
    pytest.mark.test_aa_dns_proxy_setup
]
class TestDNSProxySetup(TestCase, FlowsHelpers):
    """
    Setup for DNS proxy cases: enable overlay manager, auto subnet, add zones, overlays.
    author: srath
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.zones = self.drive_data['zones']
        self.catchall = self.drive_data['overlays'][0]
        self.loopbackint = self.drive_data['loopbacks'][0]
        loopbackipmask = self.drive_data['loopbacks'][1]
        self.loopbackip = loopbackipmask.split("/")[0]
        self.loopbackmask = loopbackipmask.split("/")[1]
        self.sps = ApMgmGlobals.getallAppliance()
        self.loopbacksp = self.sps[2]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tunnelspsessions = [self.spsessions[0], self.spsessions[2]]
        self.tunnelUpCount = 3
        self.apply_overlays = {self.catchall: None}


    def test_DNSPROXYSetup(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.__enableSubnetSharingAndAddLocal()

        self.step.genStep("Add Overlays: %s" % self.catchall)
        self.__addOverlays()

        self.step.genStep("Apply Overlay")
        self. __applyOverlays()

        self.step.genStep("Verify Tunnels on SP")
        self.verifyTunnelsUpCount(self.tunnelspsessions, self.tunnelUpCount, interval=10)

        self.step.genStep("configure loopback ip.")
        self.__addloopback(sps=[self.loopbacksp])

        self.step.genStep("Add zones: %s." % self.zones)
        self.__addZones(self.zones)

    def __addZones(self, zones):
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i+1)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def __addOverlays(self):
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
#        catchall_zoneid = int(zones_rest.keys()[zones_rest.values().index({'name': self.catchall})])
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

    def __applyOverlays(self):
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

    def __enableSubnetSharingAndAddLocal(self):
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subents, x), self.sps))

    def __addloopback(self, sps=None, interface=None, ip=None, mask=None, label="", zone=0):
        if interface is None:
            interface = self.loopbackint
        if ip is None:
            ip = self.loopbackip
        if mask is None:
            mask = self.loopbackmask
        if sps is None:
            sps = self.sps

        loopback_data = {interface: {"admin": 'true', "ipaddr": ip, "nmask": mask, "label": label, "zone": zone}}
        list(map(lambda x: appliancePostBySp(RestURL.LOOPBACK, loopback_data, x), sps))

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
