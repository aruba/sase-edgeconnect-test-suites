from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
#from api.common.gms_apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import copy


class VxoaIntraSegmentFlowRedirectionVrfTemp(SystemVxoaVRFTemp):
    """
    This is a template for intra segment flow redirection feature testcases
    author: gboga
    """

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.sp3 = self.sps[2]
        self.sp4 = self.sps[3]
        self.default_segment = self.drive_data['all_segments'][0]
        self.zones = self.drive_data['all_zones']
        self.default_zone = self.zones[0]
        self.red_zone = self.zones[1]
        self.green_zone = self.zones[2]
        self.red_segment = self.drive_data['all_segments'][1]
        # self.default_segment_id = self.get_segment_id(self.default_segment)
        # self.red_segment_id = self.get_segment_id(self.red_segment)
        self.BIO = self.drive_data["BIO"][0]
        # appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # self.a_ne = [x for x in appliances if x['hostName'].endswith('a') or x['hostName'].endswith('A')][0]['id']
        # self.b_ne = [x for x in appliances if x['hostName'].endswith('b') or x['hostName'].endswith('B')][0]['id']
        # self.c_ne = [x for x in appliances if x['hostName'].endswith('c') or x['hostName'].endswith('C')][0]['id']
        # self.d_ne = [x for x in appliances if x['hostName'].endswith('d') or x['hostName'].endswith('D')][0]['id']
        self.sp_names = [self.sp1['name'], self.sp2['name']]
        # self.nepks = [self.a_ne, self.b_ne]
        self.underlay_tunnels = ["to_"+self.sp1["name"]+"_"+self.BIO, "to_"+self.sp4["name"]+"_"+self.BIO, "to_"+self.sp2["name"]+"_"+self.BIO]
        self.src_ip = self.tb_params["TGD-ETH1"]
        self.dst_ip = self.tb_params["TGA-ETH1"]
        self.vrrp_interface = self.drive_data["vrrp_interface"][0]
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": self.vrrp_interface,
                    "enable": "Up",
                    "holddown": 60,
                    "vipaddr": self.tb_params["VRRP_AB-IP"],
                    "adv_timer": 1,
                    "priority": 100,
                    "pkt_trace": False,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva_vrrp_by_default"
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": self.vrrp_interface,
                    "enable": "Up",
                    "holddown": 60,
                    "vipaddr": self.tb_params["VRRP_AB-IP"],
                    "adv_timer": 1,
                    "priority": 150,
                    "pkt_trace": False,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default"
                }
            }
        }
        self.tg_names = ["TGA", "TGD"]
        self.tgs = createTgSessions(self.tg_names)

    def configVRRPByRest(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                vrrp_tmp = {
                    "adv_timer": exp_vrrp['adv_timer'],
                    "preempt": exp_vrrp['preempt'],
                    "pkt_trace": exp_vrrp["pkt_trace"],
                    "holddown": exp_vrrp["holddown"],
                    "auth": exp_vrrp['auth'],
                    "desc": exp_vrrp['desc'],
                    "enable": exp_vrrp['enable'],
                    "priority": exp_vrrp['priority'],
                    "vipaddr": exp_vrrp['vipaddr'],
                    "interface": exp_vrrp['interface'],
                    "groupId": exp_vrrp['group_id']
                }
                vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)
        time.sleep(60)

    def configFlowRedirection(self, exp_cfg={}):

        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Config flow redirection on appliance %s By Rest" % name)
            self.step.genInfo("flow redirection data: %s" % exp_cfg[str(sp)])
            flow_redirection_data = appliancePostBySp(RestURL.FLOW_REDIRECTION_CONFIG, exp_cfg[str(sp)], self.sps[sp])
            self.step.genInfo(flow_redirection_data)
        time.sleep(60)

    def configPeerPriority(self, peer_data, sp):

        self.step.genInfo("peer priority data: %s" % peer_data)
        peer_priority_data = appliancePostBySp(RestURL.PEER_PRIORITY2, peer_data, sp)
        self.step.genInfo(peer_priority_data)
        time.sleep(60)

    def configLicense(self, data, sps):
        self.step.genStep("Enable Boost on License & Registration EdgeConnect page.")
        for sp in sps:
            res = appliancePostBySp(RestURL.SPPORTAL_LICENSES_EC, data, sp)
            self.step.genInfo(res)

        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

    def removeVRRPByRest(self, sps):
        for sp in sps:
            vrrp_data = []
            self.step.genStep("Remove VRRP on appliance %s By Rest" % sp["name"])
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, sp)
            self.step.genInfo(add_vrrp)

    def removeFlowRedirection(self, sps):
        exp_cfg = {
                    "flow_redir": False,
                    "interface": "mgmt1",
                    "peerIPStatusList": [],
                    "wait_time": 50
                  }
        for sp in sps:
            self.step.genStep("remove flow redirection on appliance %s By Rest" % sp["name"])
            self.step.genInfo("flow redirection data: %s" % exp_cfg)
            flow_redirection_data = appliancePostBySp(RestURL.FLOW_REDIRECTION_CONFIG, exp_cfg, sp)
            self.step.genInfo(flow_redirection_data)

    def removePeerPriority(self, sps):

        peer_data = {}
        for sp in sps:
            self.step.genStep("remove peer rpiority on appliance %s By Rest" % sp["name"])
            self.step.genInfo("peer priority data: %s" % peer_data)
            peer_priority_data = appliancePostBySp(RestURL.PEER_PRIORITY2, peer_data, sp)
            self.step.genInfo(peer_priority_data)

    def sshLogin(self, src_tg, dst_tg):

        dst_tg_name = dst_tg.session["name"].split("-")[-1]
        dst_tg_datapath_ip = self.tb_params[dst_tg_name +"-ETH1"]
        src_tg.execute_async('expect')
        src_tg.execute_async('set timeout 60')
        src_tg.execute_async('spawn ssh -o ConnectTimeout=30 -l %s %s' % (dst_tg.session["login"], dst_tg_datapath_ip))
        src_tg.execute_async('expect >')
        src_tg.execute_async('expect eof')
        src_tg.execute_completed()
        time.sleep(15)
        # src_tg.execute('sshpass -p %s ssh %s@%s' % (dst_tg.session["password"], dst_tg.session["login"], dst_tg.session["datapath_ip"]))

    def abortSshLogin(self, src_tg):
        """
        Abort ssh pid by send 'killall ssh'.
        """
        src_tg.abort_execute_async()
        self.resetFlows()
        time.sleep(10)

    def addOPTRule(self, opt_rule, sp):

        opt_orig_data = applianceGetBySp(RestURL.OPTIMIZATION_MAPS, sp)
        data = copy.deepcopy(opt_orig_data)
        for priority in opt_rule:
            data["data"]["map1"]["prio"][priority] = self.opt_rule[priority]
        appliancePostBySp(RestURL.OPTIMIZATION_MAPS, data, sp)
        time.sleep(120)

    def deleteOPTRule(self, map, priority, sp):

        data = {
            map: {
                priority: ""
            }
        }
        appliancePostBySp(RestURL.OPTIMIZATION_MAP_DELETE, data, sp)

    def deleteRouteRule(self, map, priority, sp):

        data = {
            map: {
                priority: ""
            }
        }
        appliancePostBySp(RestURL.ROUTE_MAP_DELETE, data, sp)

    def verifyClusterState(self, sp, interface, loops=10, interval=10):
        self.step.genStep("Verify Cluster State on %s" % self.sps[sp]["name"])
        cluster_if = ''
        cluster_ok = 0
        # Wait untill the peer state is OK
        for i in range(loops):
            response = self.allspsessions[sp].execute('show cluster')
            cluster_if = re.findall(r'Cluster interface:\s*(\w+.*)', response, re.M)[0].strip()
            cluster_ok = response.count('OK')
            if cluster_ok >= 1:
                break
            time.sleep(interval)
        assert_equal(cluster_if, interface)
        assert_true(cluster_ok >= 1)

    def removeFlowRedirectionUsingCLI(self, spsession, ip):

        spsession.execute('no cluster peer %s' % ip)
        spsession.execute('flow-redirection disable')
        spsession.execute('flow-redirection wait-time 50')
        time.sleep(30)

    def configFlowRedirectionUsingCLI(self, spsession, interface, ip, wait_time=50):

        spsession.execute('cluster interface %s' % interface)
        spsession.execute('flow-redirection wait-time %s' % wait_time)
        spsession.execute('cluster peer %s' % ip)
        spsession.execute('flow-redirection enable')
        time.sleep(30)

    def verifyFlowRedirectionConfig(self, actual_data, expected_data):

        assert_equal(actual_data["flow_redir"], expected_data["flow_redir"], "flow redirection flag is not same")
        assert_equal(actual_data["peerIPStatusList"], expected_data["peerIPStatusList"], "flow redirection peer ip is not same")
        assert_equal(actual_data["wait_time"], expected_data["wait_time"], "flow redirection wait_time is not same")
        assert_equal(actual_data["interface"], expected_data["interface"], "flow redirection interface is not same")


    def verifyFlowRedirection(self, spsession, from_to, expected_flow, pkts):
        """
        offshore4-VXB (config) # show  flow-redirection

        Flow Redirection is enabled
        Flow Redirection wait time - 50ms

        From Peer       Current Flows   Total Pkts      Total Bytes
        ---------       -------------   ----------      -----------
        <redacted-ip>       0               0               0
                        -------------   ----------      -----------
                TOTAL:  0               0               0

        To Owner        Current Flows   Total Pkts      Total Bytes
        --------        -------------   ----------      -----------
        <redacted-ip>       1               76854           3145960
                        -------------   ----------      -----------
                TOTAL:  1               76854           3145960
        """
        # We will check and verify the TOTAL Current Flows under the From Peer or To Owner have one flow.
        output = spsession.execute('show flow-redirection')
        assert_true(int(re.findall(r'TOTAL:\s*(\w+)', output, re.M)[from_to]) >= expected_flow, "Current flow count is not proper")
        total_pkts = int(re.findall(r'TOTAL:\s*(\w+\s*.\w+)', output, re.M)[0].split("\t")[-1])
        assert_true(total_pkts > pkts, "Counts in show flow-redirection is not getting updated")

    def getTotalPkts(self, spsession, from_to):
        """
        offshore4-VXB (config) # show  flow-redirection

        Flow Redirection is enabled
        Flow Redirection wait time - 50ms

        From Peer       Current Flows   Total Pkts      Total Bytes
        ---------       -------------   ----------      -----------
        <redacted-ip>       0               0               0
                        -------------   ----------      -----------
                TOTAL:  0               0               0

        To Owner        Current Flows   Total Pkts      Total Bytes
        --------        -------------   ----------      -----------
        <redacted-ip>       1               76854           3145960
                        -------------   ----------      -----------
                TOTAL:  1               76854           3145960
        """
        # We will check and verify the TOTAL Current Flows under the From Peer or To Owner have one flow.
        output = spsession.execute('show flow-redirection')
        total_pkts = int(re.findall(r'TOTAL:\s*(\w+\s*.\w+)', output, re.M)[from_to].split("\t")[-1])
        return total_pkts