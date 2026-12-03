import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsdatabase import setGeoLocation

pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_orchestrator_load_balancing_edge_ha,
    pytest.mark.skip()
]
class Test3rdPartyIpsecZscalerOrchestratorLoadBalancingEdgeHA(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-52115: Test Zscaler Orchestration load balancing with Edge HA

    author: yizhang
    """
    def init(self):
        self.nepk = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['hostName'] == self.sps[0]['name']][0]['id']
        self.ol = {"name":"zscaler",
                   "topology":{"topologyType":1,"hubs":[],"useRegions":False,"externalHubs":[]},
                   "match":{"interfaceLabel":"4"},
                   "wanPorts":{"primary":["1"],"backup":[],"multiCrossConnect":{}},
                   "internetPolicy":{"policyList":["sp_zscaler","backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}}}
        self.third_tunnel_name = ["ThirdParty_Zscaler_MPLS1_Primary_Z1", "ThirdParty_Zscaler_MPLS1_Primary_Z2",
                                  "ThirdParty_Zscaler_INET1_Primary_Z1", "ThirdParty_Zscaler_INET1_Primary_Z2"]
        self.primary_z1 = [self.third_tunnel_name[0], self.third_tunnel_name[2]]
        self.primary_z2 = [self.third_tunnel_name[1], self.third_tunnel_name[3]]
        self.zscaler_interace_labels = ['2', '1']
        self.zscaler_local_ips = [self.tb_params['ecv1-wan0-ip'], (lab_credentials.get('ip_2857'))]
        self.domain_names = self.drive_data['domain_name']

    def test_3rdpartyipsec_zscaler_orchestrator_load_balancing_edge_ha(self):
        self.ecv1_ne, self.ecv3_ne = self.getApplianceID()
        self.setupHA()
        self.addZscalerSubscription()
        self.enableMultipleOrchForOneZscaler()
        self.setOrchestratorZscalerInterfaceLabels()
        setGeoLocation(self.nepk)
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()
        self.verifyZscalerVpnCredentialLocationDeployed()
        self.verifyZscalerTunnelsState()
        self.sendFlows()
        self.verifyFlows(self.primary_z1)
        self.abortFlows()

        self.adminDownTunnels(self.primary_z1)

        self.sendFlows()
        self.verifyFlows(self.primary_z2)
        self.abortFlows()

    def restore(self):
        self.ol = None
        self.nepk = None
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()
        self.restoreMultipleOrchForOneZscaler()
        self.deleteZscalerSubscription()
        self.restoreHADeployment()

    def sendFlows(self):
        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)
        self.step.genStep("Generate 4 flows: %s." % self.domain_names)
        for name in self.domain_names:
            cmd = "nohup curl --limit-rate 1B -k -L %s > /dev/null &" % name
            self.step.genStep("Execute: %s" % cmd)
            self.tg['tgsess'].execute(cmd)
            self.step.genInfo("Sleep 15 seconds.")
            time.sleep(15)

    def verifyFlows(self, exp_tunnels_list):
        self.step.genStep("Verify flows are load balancing.")
        assert_true(self.verifyFlowsCount(4))
        self.step.genStep("%s" % self.flows)
        act_tunnels = []
        for flow in self.flows:
            act_tunnels.append([flow[27], flow[28]])
        exp_tunnels = []
        for t in exp_tunnels_list:
            exp_tunnels.append([t, t])
            exp_tunnels.append([t, t])
        self.step.genInfo("Act: %s, exp: %s." % (act_tunnels, exp_tunnels))
        assert_true(assertRecordsEqual(act_tunnels, exp_tunnels))

    def adminDownTunnels(self, tunnels):
        for t in tunnels:
            self.step.genStep("Admin down tunnel: %s." % t)
            t_id = re.findall(r'passThrough_\d+', self.spsessions[0].execute("show tunnel %s brief " % t))[0]
            self.spsessions[0].execute("interface tunnel %s admin down" % t_id)
        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)

