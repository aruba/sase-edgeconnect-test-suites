import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_interfaces,
    pytest.mark.historical_wan_interfaces_stats,
    pytest.mark.test_route_policy_match_dscp
]
class TestLan0BytesRXPingOpt(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-50515: automation for route policy not matching decimal DSCP value
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        if self.tb_para['testbed_type'] == 'hardware':
            self.tgs = createSpecificTgInfos(["autopfb-tga1"], params_match_rule="full")

        else:
            self.tgs = createSpecificTgInfos(["autoul-tga1"], params_match_rule="full")  # This name is from Components section
        #self.tgs = createSpecificTgInfos(["autoul-tga1"], params_match_rule="full")  # This name is from Components section
        self.tgs.append(None)
        self.tunnel_mode = "udp"

    def before(self):
        pass

    def test_route_policy_match_dscp(self):
        self.systemVxoaHistoricalWanInterfacesStatsTemp()

    def setRoutePolicy(self):
        for i in range(2):
            deleteRoutePolicies(self.spsessions[i])
            self.spsessions[i].execute('no access-list yotan_acl 10')
            self.spsessions[i].execute('access-list yotan_acl 10 permit matchstr dscp:af43')

            self.spsessions[i].execute("no route-map map1 10")
            self.spsessions[i].execute("route-map map1 10 match acl yotan_acl")
            self.spsessions[i].execute("route-map map1 10 set auto-optimize if-down pass-through")


    def send_Verify_Traffic(self, server_tg, client_tg):
        self.tgs[0]['tgsess'].execute("nohup ping -Q 152 %s &" % self.tb_para["tgb1-eth1"])
        time.sleep(2)
        for i in range(16):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[self.tb_para["tgb1-eth1"], self.tb_para["tga1-eth1"]])
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Priority in Map (ACL)" in json_data.keys():
                        if "10" in json_data["Priority in Map (ACL)"]:
                            find = True
                            break
                    elif "Priority in Map" in json_data.keys():
                        if "10" in json_data["Priority in Map"]:
                            find = True
                            break
            if find:
                break
            else:
                self.spsessions[0].execute("show active-flows")
                time.sleep(2)
        assert_true(i < 15)

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_get = []
        if len(ips) == 0:
            flows = filter(lambda x: val.lower() in str(x[col]).lower(),
                           applianceGet(RestURL.FLOWS, other_app)['flows'])
        else:
            flows = filter(
                lambda x: val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips), applianceGet(RestURL.FLOWS, other_app)['flows'])
        details = {}
        for flow in flows:
            details = {}
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in info.keys():
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in info[tab].keys():
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in dtl.keys():
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            flows_get.append(details)
        return flows_get

    def tearDown(self):
        try:
            self.tearDown_Case()
            if len(self.tgs) > 0:
                pingAbort(self.tgs[0])
                clearAllTgInfos(self.tgs)
            map(lambda x: x.close(), self.spsessions)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




