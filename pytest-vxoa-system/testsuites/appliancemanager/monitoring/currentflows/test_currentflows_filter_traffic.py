import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.test_currentflows_filter_traffic,
    pytest.mark.skip()
]
class TestFltTraffic(unittest.TestCase):
    """
    Verify the filter Traffic works correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tunnels = [x['alias'] for x in list(applianceGet(RestURL.TUNNELS, 'no').values())]
        self.tunnel_name = [x for x in tunnels if self.drive_data["route_policy_tcp"][1] in x][0]
        self.step.genStep("Configure router policy")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        deleteRoutePolicies(self.spsession)
        self.spsession.execute("route-map map1 10 match matchstr protocol:tcp")
        self.spsession.execute("route-map map1 10 set tunnel %s if-down pass-through" % self.tunnel_name)
        self.cf = CurrentFlows()
        self.traf_opts = self.drive_data['filter_traffic_options']
        self.tunnel_opts = self.drive_data['route_policy_tunnel']
        self.tgnfos = createAllTgInfos()

    def __modRoutePolicy(self, tunnel):
        """
        Modify Tunnel by CLI
        tunnel: tunnel_name
        """
        self.spsession.execute("route-map map1 10 set %s" % tunnel)
    
    def __verifyFltTraffic(self, exp_num):
        """
        Verify the number of flow is displayed correctly when different Traffic filters are applied
        exp_num: a list, number of entry displayed in the table
        e.g.[All Traffic,Optimized Traffic,Policy Drop,Pass-through Shaped,Pass-through Unshaped,tunnel_name]
        """
        for i in range(len(exp_num)):
            self.step.genStep("Current Flows: apply Traffic filter '%s'" % self.traf_opts[i])
            self.cf.be.select(ui_name=self.cf.el['select def_traffic']).set(self.traf_opts[i])
            if self.traf_opts[i] == 'Tunnel':
                sec_xp = self.cf.be.icon(attr=self.cf.el['icon tunnel_list']).xpath
                self.cf.be.inputbox(ui_name=self.cf.el['inputbox tunnel'], section=sec_xp).set(self.tunnel_name)
            self.step.genInfo("%s entry is displayed" % exp_num[i])
            assert_true(self.cf.verifyCurrFlowsCount(expected=exp_num[i]))
        
    def test_FltTraffic(self):
        self.step.genStep("Verify current flows table is empty")
        assert_true(self.cf.verifyCurrFlowsCount())
        self.step.genStep("Generate a flow")
        sshLogin(self.tgnfos[0], self.tgnfos[1])
        
        #<tunnel>
        self.__verifyFltTraffic([1,1,0,0,0])
        abortSshLogin(self.tgnfos[0])
        
        #[pass-through]
        self.__modRoutePolicy(self.tunnel_opts[0])
        assert_true(self.cf.verifyCurrFlowsCount())
        sshLogin(self.tgnfos[0], self.tgnfos[1])
        self.__verifyFltTraffic([1,0,0,1,0])
        abortSshLogin(self.tgnfos[0])
        
        #[pass-through-unshaped]
        self.__modRoutePolicy(self.tunnel_opts[1])
        assert_true(self.cf.verifyCurrFlowsCount())
        sshLogin(self.tgnfos[0], self.tgnfos[1])
        self.__verifyFltTraffic([1,0,0,0,1])
        abortSshLogin(self.tgnfos[0])

        #[drop]
        self.__modRoutePolicy(self.tunnel_opts[2])
        assert_true(self.cf.verifyCurrFlowsCount())
        sshLogin(self.tgnfos[0], self.tgnfos[1])
        self.__verifyFltTraffic([1,0,1,0,0])
        
    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSshLogin(self.tgnfos[0])
            clearAllTgInfos(self.tgnfos)
            deleteRoutePolicies(self.spsession)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
