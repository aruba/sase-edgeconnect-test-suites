import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.hairpin_te_1375,
    pytest.mark.test_03_CDF_TE_1375_Local_LAN_Routing
]
class test_03_CDF_TE_1375_Local_LAN_Routing(SystemVxoaHairPinningTemp, SystemVxoaTemp,TestCase):
    """
    vxoa: TE-1375
    Scenario 2 (Local LAN Routing)
    TEST Overlay having Hub and spoke topology and  breakout policy as Breakout via Overlay and peer unavailable action as
    Use Passthrough is configured
    ECVA is added as a hub Appliance
    From TGC execute a wget --no-check-certificate  <URL for download on TGA> and verify it succeeds
    Filter Flows for ECVB  with port 80 and verify that 1 Active flows are getting created for the destination


    author: Natasha
    """

    def init(self):
        # ECs
        self.sp_name = ['a']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['a2', 'a1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

        # default port testing
        self.ports = [['80']]
        # expected flow go through tunnel
        self.exp_flows = 1
        # sometime outbound tunnel is 'None' for iperf return
        self.tg_int = (lab_credentials.get('ip_0841'))
        self.wan1_int = (lab_credentials.get('ip_2194'))

        self.advertize = "advertize enable"
        self.gmsrest = GmsRest()

    def __configExternalRoute(self, sp):
        self.spsessions[0].execute(('no subnet 0.0.0.0/0 nexthop %s') % self.wan1_int)
        time.sleep(5)
        self.spsessions[sp].execute(('subnet 0.0.0.0/0 nexthop %s interface lan1 metric 40') % self.tg_int)
        self.spsessions[sp].execute(('subnet 0.0.0.0/0 nexthop %s dir from-wan') % self.tg_int)
        self.spsessions[sp].execute('write mem')
        time.sleep(5)
        self.spsessions[sp].execute(('subnet 0.0.0.0/0 nexthop %s interface wan1 metric 50') % self.wan1_int)
        self.spsessions[sp].execute(('subnet 0.0.0.0/0 nexthop %s dir any') % self.wan1_int)
        self.spsessions[sp].execute('write mem')
        time.sleep(5)



    def test_03_CDF_TE_1375_Local_LAN_Routing(self):

        self.confgiHairPin('enable')

        self.step.genStep("Add hub appliance.")
        self.hub_ip = self.sps[0]['mgmt_addr']
        self.appliance_id = str(self.getApplianceID(self.sps[0]['name']))

        json_data = {
            "id": "%s" % self.appliance_id,
            "networkRole": 1,
            "site": "",
            "sitePriority": 0
        }
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.appliance_id, json_data)
        # enable subnet sharing
        self.configSubnetSharing('enable')
        # route policies auto optimized
        self.removeExistRoutePolicies()
        # add route to vxc lan0

        # config tunnels
        for i in range(1, 2):
            BIOdetail = {
                "name": "Catchall" + str(i), "topology": {"topologyType": 1}, "match": {"acl": ""},
                "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                "wanPorts": {"primary": [], "backup": [], "multiCrossConnect": {}}, "bondingPolicy": 2,
                "useBackupOnBrownout": False, "trafficClass": "1", "boostTraffic": False, "overlayFallbackOption": 3,
                "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1, "serviceLevelObjective": 1,
                                   "brownoutLossThreshold": 0, "brownoutLatencyThreshold": 0,
                                   "brownoutJitterThreshold": 0, "excludeBrownoutLinks": False,
                                   "bandwidthThreshold": 80}, "lanDscp": "trust-lan", "wanDscp": "be", "zoneId": 0
            }
            self.gmsrest.addOverlay(BIOdetail)
        # Configure BIOs
        BIOdetail = {
            "1": {"0": {"name": "Catchall1", "id": 1,
                        "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall1\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["2"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                        "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                        "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 0,
                        "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                        "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "1",
                        "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                           "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                           "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                           "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                        "useSecondaryOnBrownout": False}}
            }
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, BIOdetail)
        self.applyBIO(BIO='Catchall1', sps=self.sps)
        # send and verify flow

        self.__sendAndVerifyFlow()

    def applyBIO(self, BIO="Catchall", sps=None):
        """
        Apply overlays to appliances
        """
        self.step.genStep("Applying Overlay %s to Appliances" % BIO)
        if sps is None:
            sps = self.sps
        overlays = self.gmsrest.getOverlays()
        overlay_id = str([x for x in overlays if x['name'] == BIO][0]['id'])
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp['name']))
            self.gmsrest.addApplyOverlays(nepk=appliance_id, overlayid=overlay_id)
        self.step.genInfo("Overlay applied to appliances")
        self.step.genInfo("Waiting for Overlay to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Overlay %s applied to Appliances" % BIO)

    def getApplianceID(self, appliance_name):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'].lower() == appliance_name.lower():
                nepk = app['nePk']
        return nepk

    def __sendAndVerifyFlow(self):
        self.step.genStep('Stop all sending flows')
        self.tgs[0]['tgsess'].execute("killall -9 curl iperf ping wget")
        self.tgs[1]['tgsess'].execute("killall -9 curl iperf ping wget")
        self.spsessions[0].execute('active-flows reset-all')
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)

        # erase network memory
        self.systemNetworkMemoryErase()
        self.step.genStep("Send traffic ")
        self.tgs[0]['tgsess'].execute(("wget --bind-address=" + lab_credentials.get('ip_0841') + " --dns-timeout=60 http://" + lab_credentials.get('ip_0840') + "/test_100MB.html -O- &"))

        time.sleep(2)
        # test curl
        self.__waitAndVerifyFlows()
        self.step.genStep('Send traffic from from %s to %s with ping' % (self.tgs_name[0],self.tgs_name[1]))



    def __waitAndVerifyFlows(self, sp=0, ps=0, wait_time=60):
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])

        self.dst_ip = None
        ret = self.verifyFlowsCount(self.exp_flows,ports=self.ports[ps], sp=self.sps[0], src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'])
        assert_true(ret)

        act_details_flow1=self.getFlowDetailRest(port=self.ports[0], index=0, src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'], sp=self.sps[0])
        assert_true(act_details_flow1['General']['Route']['Ingress interface'] in ['lan1'])
        assert_true(act_details_flow1['General']['Route']['Egress interface'] in ['lan0'])


    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep('Stop all sending flows')
            self.tgs[0]['tgsess'].execute("killall -9 curl iperf ping")
            self.tgs[1]['tgsess'].execute("killall -9 curl iperf ping")

            self.step.genStep('Clear all tg information.')
            clearAllTgInfos(self.tgs)

            self.step.genStep(("Remove 0.0.0.0/0 subnet"))
            self.setHubAppliance(-1)

            self.confgiHairPin('enable')
            self.spsessions[0].execute(('no subnet 0.0.0.0/0 nexthop %s') % self.tg_int)
            time.sleep(5)
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.appliance_id,  {"id": self.appliance_id, "networkRole": 0})
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)