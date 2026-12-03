import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_snat,
    pytest.mark.networking_local_breakout,
    pytest.mark.test_state_snat_local_breakout
]
class TestStateSNATLocalBreakout(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-52051: Add a case to cover Stateful SNAT + local break out
    author: ytan
    """
    def test_state_snat_local_breakout(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Configure overlay with local breakout via wan1')
        self.configNetworkWan1OnECVA(state="connect", host_name="autovls-ecvb")
        self.spsessions[1].execute("system router rtr3 create interface wan1 wan",timeout=200)
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 inbound-max-bw 0",timeout=200)
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 outbound-max-bw 4000",timeout=200)
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 security-mode 3",timeout=200)
        self.spsessions[1].execute("system router rtr3 dhcp vlan 0 label 3",timeout=200)
        self.spsessions[1].execute("wr m",timeout=200)

        self.checkRestoreWan1(self.spsessions[1])

        self.spsessions[0].execute("no cli session paging enable")

        self.step.genStep("2. Create BIOs with Appliance ACL to match everything and local breakout.")
        self.acl_name = "acl_yotan"
        self.ol_name = "ol_yotan"
        self.bonding_policy = "1"

        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": True, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": ["3"]}}}
        self.createOverlay(overlay_data)

        self.step.genStep("Verify 2 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=50, interval=20)
        self.step.genStep("3. From traffic generators initiate traffic matching the VLAN Interface IPs and the Overlay/Underlays from ECVA to ECVB.")

        for i in range(2):
            if i == 0:
                self.step.genStep("First time, don't change Max TCP MSS value")
            else:
                mss = random.randint(1300, 8999)
                self.step.genStep("First time, change Max TCP MSS value to %d" % mss)
                self.spsessions[1].execute("system max-tcp-mss %d" % mss)
                self.spsessions[1].execute("wr m")
                self.spsessions[1].execute("show system")
                time.sleep(100)

            self.tgs[0]['tgsess'].execute(("ifconfig eth1 " + lab_credentials.get('ip_1427') + " netmask 255.255.255.0 up"))
            self.tgs[0]['tgsess'].execute(("ifconfig eth2 " + lab_credentials.get('ip_1437') + " netmask 255.255.255.0 up"))
            self.tgs[0]['tgsess'].execute("ip route del default")
            self.tgs[0]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1420') + " dev eth1"))
            time.sleep(100)
            self.google_ip = self.__getIPbyDomainName(self.tgs[0]['tgsess'], "www.google.com")
            self.step.genInfo("Domain ip of www.google.com is %s" % self.google_ip)
            assert(bool(re.search("^\d+.\d+.\d+.\d+",self.google_ip)))

            self.tgs[0]['tgsess'].execute("rm -f index.html")
            self.tgs[0]['tgsess'].execute('nohup wget --limit-rate=1k https://example.com -O index.html &', timeout=1)
            time.sleep(5)

            self.step.genStep('Verify https flows')
            self.checkTraffic(tunnel_name="Passthrough_LTE_ol_yotan")

            download_status = False
            for i in range(10):
                content = self.tgs[0]['tgsess'].execute('cat index.html')
                if "</html>" in content:
                    download_status = True
                    break
                else:
                    time.sleep(2)
            assert_true(download_status, "Download file failed, There is a bug?")

    def checkTraffic(self, tunnel_name=""):
        self.step.genInfo(("Verify flow with " + lab_credentials.get('ip_1427')))
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(ips=[self.tb_para['tgb-eth1'], self.google_ip])
            if len(flow_data) > 0:
                json_data = flow_data['General']['Route']
                self.step.genInfo(json_data)
                if "Tx Action" in list(json_data.keys()) and tunnel_name in json_data["Tx Action"] and "Rx Action" in list(json_data.keys()) and tunnel_name in json_data["Rx Action"]:
                    break
            else:
                time.sleep(10)
        assert_true(i < 9, "%s is not in Tx/Rx Action" % tunnel_name)

    def getFlowDetailRestByIPs(self, ips=[]):
        # Get flow details via Rest URL.
        # Return: a dict, flow details
        flows = []
        # flows_initial = []
        # flows_final = list
        flows = [x for x in applianceGetBySp(RestURL.FLOWS, sp=self.sps[1])['flows'] if sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        # flows_initial = applianceGetBySp(RestURL.FLOWS, sp=self.sps[1])['flows']
        # for f in flows_initial:
        #     self.step.genInfo("got: [f[9].f[16]] : %s " % str([f[9],f[16]]))
        #     self.step.genInfo("Expected: %s " % str(sorted(ips)))
        #     if [str(f[9]),str(f[16])] == sorted(ips):
        #         flows_final.append(f)
        # flows = flows_final
        details = {}
        for flow in flows:
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), self.sps[1])
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def __getIPbyDomainName(self, sess, domain_name=""):
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        if re.match(ipPattern, domain_name):
            return domain_name
        else:
            output = sess.execute("ping %s -c 3" % domain_name, timeout=200)
            ret = re.findall(ipPattern, output)
            if len(ret) > 0:
                return ret[0]
            else:
                return domain_name

    def getFlowDetailRestByApplication(self, col=17, val='2401', col2=27, val2='', col3=28, val3='', other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and val2.lower() in str(x[col2]).lower() and val3.lower() in str(x[col3]).lower()]
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            self.step.genInfo("Flow Detail Rest info: %s" % details)
            return  details

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)

        self.restoreLabels()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()

        self.tCli = TunnelsCli()
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"
        self.spsessions[1].execute(("interface lan0 vrrp 10 ip " + lab_credentials.get('ip_1420')))
        self.spsessions[1].execute("interface lan0 vrrp 10 priority 130")
        self.spsessions[2].execute(("interface lan0 vrrp 10 ip " + lab_credentials.get('ip_1420')))
        self.spsessions[2].execute("interface lan0 vrrp 10 priority 128")

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def tearDown_Case(self):
        self.configNetworkWan1OnECVA(state="disconnect", host_name="autovls-ecvb")
        self.spsessions[1].execute("system max-tcp-mss 9000")
        self.spsessions[1].execute("wr m")
        self.spsessions[1].execute("show system")

        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        self.tgs[0]["tgsess"].execute("killall wget")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        # self.unConfigInternetTrafficSNAT()

        self.tgs[0]['tgsess'].execute("ip route del default")
        self.tgs[0]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_2181') + " dev eth0"))

