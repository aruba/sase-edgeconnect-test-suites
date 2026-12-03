import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_rlog,
    pytest.mark.test_aa_zbf_rlog_setup
]
class TestZBFRLOGSetup(TestCase):
    """
    Setup for Zone Based Firewall Remote logging cases: enable overlay manager, auto subnet, add zones, overlays.
    author: srath
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.zones = self.drive_data['zones']
        self.business = self.drive_data['overlays'][0]
        self.catchall = self.drive_data['overlays'][1]
        self.icmp = self.drive_data['overlays'][2]
        self.service_name = self.drive_data['service_name'][0]
        self.ports_business = self.drive_data['ports_business']
        self.business_allowed = "|".join(self.ports_business)
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step.genStep("Disabling the New Firewall Zoning")
        self.data = {
            "enable": False
        }
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, self.data)


    def test_ZBFRLOGSetup(self):
        #self.step.genStep("Enable Overlay Manager.")
        #self.__enableOverlayManager()

        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.__enableSubnetSharingAndAddLocal()

        self.step.genStep("Add zones: %s." % self.zones)
        self.__addZones(self.zones)

        self.step.genStep("Add Overlays: %s, %s, %s." % (self.business, self.icmp, self.catchall))
        self.__addOverlays()

    def __addServiceName(self):
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, {"service_1": {"name": self.service_name}})

    def __enableOverlayManager(self):
        overlay_data = {
          "enable": 'true',
          "autoReclassifyValues": 60,
          "resetAllFlows": 'false',
          "tunnelMode": "ipsec",
          "ipsecPresharedKey": "automation",
          "pollingInterval": 60,
          "settings": {
            "MPLS1": {
              "admin": "up",
              "retryCount": 30,
              "dscp": "be",
              "autoMaxBandwidthEnabled": 'true',
              "mode": "ipsec",
              "udpDestinationPort": 12000,
              "udpFlows": 0,
              "ipsecAntiReplayWindow": "",
              "authenticationAlgorithm": "SHA1",
              "encryptionAlgorithm": "Auto",
              "autoMtu": 'true',
              "mtu": 1500,
              "reorderWait": 100,
              "selectedFec": "",
              "fecMaxRatio": 10,
              "fecMinRatio": 1,
              "dhgroup": "",
              "dpdDelay": 0,
              "dpdRetry": 0,
              "exchangeMode": "",
              "fastfailWaitBase": 150,
              "fastfailWaitRtt": 5,
              "idStr": "",
              "idType": "",
              "ikeAuthenticationAlgorithm": "SHA1",
              "ikeEncryptionAlgorithm": "Auto",
              "ikeLifetime": 360,
              "jitter": 0,
              "latency": 0,
              "lifebytes": 0,
              "lifetime": 0,
              "lossVal": 0,
              "pfs": 'false',
              "pfsgroup": "",
              "selectedFastfail": 0
            },
              "INET1": {
                  "admin": "",
                  "retryCount": 30,
                  "dscp": "be",
                  "autoMaxBandwidthEnabled": 'true',
                  "mode": "ipsec",
                  "udpDestinationPort": 12000,
                  "udpFlows": 0,
                  "ipsecAntiReplayWindow": "",
                  "authenticationAlgorithm": "SHA1",
                  "encryptionAlgorithm": "Auto",
                  "autoMtu": 'true',
                  "mtu": 1500,
                  "reorderWait": 100,
                  "selectedFec": "",
                  "fecMaxRatio": 10,
                  "fecMinRatio": 1,
                  "dhgroup": "",
                  "dpdDelay": 0,
                  "dpdRetry": 0,
                  "exchangeMode": "",
                  "fastfailWaitBase": 150,
                  "fastfailWaitRtt": 5,
                  "idStr": "",
                  "idType": "",
                  "ikeAuthenticationAlgorithm": "SHA1",
                  "ikeEncryptionAlgorithm": "Auto",
                  "ikeLifetime": 360,
                  "jitter": 0,
                  "latency": 0,
                  "lifebytes": 0,
                  "lifetime": 0,
                  "lossVal": 0,
                  "pfs": 'false',
                  "pfsgroup": "",
                  "selectedFastfail": 0
              },
              "INET2": {
                  "admin": "",
                  "retryCount": 30,
                  "dscp": "be",
                  "autoMaxBandwidthEnabled": 'true',
                  "mode": "ipsec",
                  "udpDestinationPort": 12000,
                  "udpFlows": 0,
                  "ipsecAntiReplayWindow": "SHA1",
                  "authenticationAlgorithm": "Auto",
                  "encryptionAlgorithm": "",
                  "autoMtu": 'true',
                  "mtu": 1500,
                  "reorderWait": 100,
                  "selectedFec": "",
                  "fecMaxRatio": 10,
                  "fecMinRatio": 1,
                  "dhgroup": "",
                  "dpdDelay": 0,
                  "dpdRetry": 0,
                  "exchangeMode": "",
                  "fastfailWaitBase": 150,
                  "fastfailWaitRtt": 5,
                  "idStr": "",
                  "idType": "",
                  "ikeAuthenticationAlgorithm": "SHA1",
                  "ikeEncryptionAlgorithm": "Auto",
                  "ikeLifetime": 360,
                  "jitter": 0,
                  "latency": 0,
                  "lifebytes": 0,
                  "lifetime": 0,
                  "lossVal": 0,
                  "pfs": 'false',
                  "pfsgroup": "",
                  "selectedFastfail": 0
              }
          },
          "enableAutoSaveOnVXOA": 'true',
          "enableTemplateApply": 'false'
        }
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, {'enable': True})
        #postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_data)
    def __addZones(self, zones):
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i+1)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def __addOverlays(self):
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        business_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.business})])
        catchall_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.catchall})])
        icmp_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.icmp})])
        ol_business = {'name': self.business,
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': business_zoneid,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Business\":{\"entry\":{\"1000\":{\"either_port\":\"10116|4125|3785\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        ol_catchicmp = {'name': self.icmp,
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': icmp_zoneid,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Icmp\":{\"entry\":{\"1000\":{\"protocol\":\"icmp\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        ol_catchall = {'name': self.catchall,
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': catchall_zoneid,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(ol_business)
        self.gmsrest.addOverlay(ol_catchall)
        self.gmsrest.addOverlay(ol_catchicmp)


    def __enableSubnetSharingAndAddLocal(self):
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subents, x), self.sps))

    def __disableEnforceOverlay(self):
        list(map(lambda x: x.execute("system enforce-overlay disable"), self.spsessions))

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
