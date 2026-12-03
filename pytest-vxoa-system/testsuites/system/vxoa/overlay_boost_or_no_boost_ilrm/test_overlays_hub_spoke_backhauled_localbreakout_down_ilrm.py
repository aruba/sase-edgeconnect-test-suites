import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.cli.flowscli import FlowsCli
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_overlay_boost_ilrm,
    pytest.mark.overlays_boosts_common_ilrm,
    pytest.mark.test_overlays_hub_spoke_backhauled_localbreakout_down_ilrm
]
class TestOverlaysHubSpokeBackhauledLocalbreakoutDownIlrm(SystemVxoaBoostPerOverlayIlrmTemp, FlowsHelpers, TestCase):
    """
    VXOA-62362: Automation task for VXOA-48054 Traffic is not back-hauled when local breakout circuit is down in ILRM mode
    author: ytan, lab_user
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        self.tgs = createSpecificTgInfos(["tga1", "tgb1"], params_match_rule='full')  # This name is from Components section
        try:
            self.wanemsession = createWanemCliSession()
        except Exception as e:
            logging.info("error is %s" %e)
        self.fCli = FlowsCli()

    def test_overlays_hub_spoke_backhauled_localbreakout_down_ilrm(self):
        self.step.genStep("Create overlay with hub & spoke structure, spb as hub.")
        self.add_Apply_Overlay()
        version_gms = GmsTestGlobals.getGMSVersion()
        if version_gms.startswith("8.8"):
            self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=9, loops=40, interval=20, passthroughinclude=True)
        else:
            self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=20, passthroughinclude=False)

        state = False
        for i in range(10):
            output = self.spsessions[0].execute("show ip-tracking manager")
            state = False
            lines = output.splitlines()
            for line in lines:
                if "Oper Status:" in line and "Up" in line:
                    state = True
                    break
            if not state:
                time.sleep(5)
            else:
                break
        assert_true(state, "IPSLA status is not expected after overlay applied!")

        self.step.genStep(("Configure 0.0.0.0 on hub and check spoke learned"))
        self.spsessions[1].execute("vrf id 0 Default")
        self.spsessions[1].execute(("subnet 0.0.0.0/0 nexthop 0.0.0.0 interface default metric 50"))
        self.spsessions[1].execute(("subnet 0.0.0.0/0 advertize enable"))
        self.spsessions[0].execute(("system router rtr4 ip " + lab_credentials.get('ip_2244') + " security-mode 3"))
        self.spsessions[1].execute(("system router rtr6 ip " + lab_credentials.get('ip_2243') + " security-mode 3"))

        time.sleep(10)
        state = False
        for i in range(10):
            state = False
            output = self.spsessions[0].execute("show subnet learned")
            lines = output.splitlines()
            for line in lines:
                if ("0.0.0.0") in line:
                    state = True
                    break
            if state:
                break
            else:
                time.sleep(10)
        assert_true(state, ("0.0.0.0 not learned on spoke"))

        ip = self.getIp()
        self.tgs[0]["tgsess"].execute("nohup ping www.google.com &")
        ret = self.verifyFlows(ips=[(lab_credentials.get('ip_1900')), ip], tunnel="Passthrough_INET1")
        assert_true(ret, "Ping www.google.com should go through pass-through internel traffic.")

        self.step.genStep("Down wan1 interface to make IPSLA down.")
        self.spsessions[0].execute("interface wan1 shutdown")
        time.sleep(50)
        state = False
        for i in range(10):
            output = self.spsessions[0].execute("show ip-tracking manager")
            state = False
            lines = output.splitlines()
            for line in lines:
                if "Oper Status:" in line and "Down" in line:
                    state = True
                    break
            if not state:
                time.sleep(5)
            else:
                break
        assert_true(state, "IPSLA status is down yet, please increase waiting time.")

        ip = self.getIp()
        self.tgs[0]["tgsess"].execute("nohup ping www.google.com &")
        ret = self.verifyFlows(ips=[(lab_credentials.get('ip_1900')), ip], tunnel=self.ol)
        assert_true(ret, "Ping www.google.com should go through tunnel since IPSLA is down.")

    def getIp(self):
        output = self.tgs[0]["tgsess"].execute("ping www.google.com -c 4")
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        ret = re.findall(ipPattern, output)
        if len(ret) > 0:
            self.step.genInfo("www.google.com ip address is: %s" % ret[0])
            return ret[0]
        else:
            self.step.genInfo("ERROR :www.google.com ip address is: %s" % ret)

    def verifyFlows(self, loops=20, ips=[], tunnel=""):
        for i in range(loops):
            self.step.genInfo("Try %d times to check flow: %s" % (i, tunnel))
            self.flows = self.fCli.getFlows(self.spsessions[0])
            for flow in self.flows['Flows']:
                if flow["ip1"] in ips and flow["ip2"] in ips and tunnel in flow["tunnel"]:
                    self.step.genInfo("Found the right flow and return.")
                    return True
            time.sleep(5)

    def tearDown_Case(self):
        self.spsessions[0].execute("no interface wan1 shutdown", timeout=20)
        self.spsessions[1].execute(("no subnet 0.0.0.0/0"))
        self.spsessions[0].execute("no route-map map1 10")
        self.spsessions[0].execute("wr m")

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Boost License set to %s and apply it to appliances." % (self.ol, self.isBoost))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()

        self.step.genStep("Add acl on both appliances.")
        self.acl_name = genRandomChar("alphabet", 8)
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                "topology": {
                    "topologyType": 2,
                    "hubs": [
                        b_ne
                    ],
                    "useRegions": False
                },
                "internetPolicy": {
                    "policyList": [
                        "local_breakout",
                        "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                        "primary": [
                            wan_labels[self.drive_data['wan_labels'][1]]
                        ],
                        "backup": []
                    }
                },
                "hubInternetPolicies": {},
                'boostTraffic': self.isBoost,
                "overlayFallbackOption": 2,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=20)
        time.sleep(60)

