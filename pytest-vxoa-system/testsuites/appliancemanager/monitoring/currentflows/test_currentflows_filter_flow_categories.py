import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.currentflowsTC_04,
    pytest.mark.skip()
]
class TestFltFlowCategories(unittest.TestCase):
    """
    Verify the filter for Flow Categories in the Current Flows page
    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        assert_true(Login().login())
        self.cf = CurrentFlows()
        self.tgs_info = createAllTgInfos()
        self.tga = self.tgs_info[0]
        self.tgb = self.tgs_info[1]
        self.fc_links = [self.cf.el['button def_stale'], self.cf.el['button def_asy'], self.cf.el['button def_pass_through'], self.cf.el['button def_all']]
        self.step.genInfo("Reset tunnels before running the flow test.")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        resetTunnel(self.spsessions, self.sps)
        list(map(lambda x: x.close(), self.spsessions))

    def __verifyFlowsCount(self, count):
        for n, link in enumerate(self.fc_links):
            self.step.genInfo("Click on '%s' link under Flow Categories" % link)
            self.cf.be.button(ui_name=link).click(1)
            self.step.genInfo("Flows count for '%s' link should be %s" % (link, count[n]))
            time.sleep(5)
            fca_count = self.cf.getFlowCategoriesCount()
            assert_true(self.cf.verifyCurrFlowsCount(interval=1, loops=30, expected=int(count[n])))
            assert_true(int(fca_count[link]) >= count[n])
            self.step.genInfo("Displayed and Matched count should be %s." % count[n])
            assert_true(int(fca_count['Displayed']) >= count[n])
            assert_true(int(fca_count['Matched']) >= count[n])
        self.cf.be.button(ui_name=self.fc_links[-1]).click()

    def test_FltFlowCategories(self):
        self.step.genStep("Configure a new Route Policies, set Destination with [pass-through] for icmp flow on both appliances.")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        tunnels = []
        for n in range(len(self.spsessions)):
            spsession = self.spsessions[n]
            deleteRoutePolicies(spsession)
            tunnels.append([x['alias'] for x in list(applianceGet(RestURL.TUNNELS, other_app='no' if n == 0 else 'yes').values())])
            spsession.execute("route-map map1 10 match matchstr protocol:icmp")
            spsession.execute("route-map map1 10 set pass-through shaped")

        self.step.genInfo("Verify the flow table is empty.")
        assert_true(self.cf.verifyCurrFlowsCount(5, 5, 0))
        self.step.genStep("Generate 1 ICMP flow.")
        pinging(self.tga, self.tgb)
        assert_true(self.cf.verifyCurrFlowsCount(5, 5, 1))

        self.step.genStep("Verify flow count 'Pass-Through' is updated.")
        self.__verifyFlowsCount([0, 0, 1, 1])

        self.step.genStep("Configure a new Route Policies, set Destination for tcp flow with tunnel on the local side appliance, pass-through on another side.")
        for n in range(len(self.spsessions)):
            spsession = self.spsessions[n]
            spsession.execute("route-map map1 20 match matchstr protocol:tcp")
            if n == 0:
                tunnel_name = [x for x in tunnels[n] if self.drive_data["route_policy_tcp"][1] in x][0]
                spsession.execute("route-map map1 20 set tunnel %s" % tunnel_name)
            else:
                spsession.execute("route-map map1 20 set pass-through shaped")

        self.step.genStep("Generate 1 TCP flow.")
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, ['21'])
        assert_true(self.cf.verifyCurrFlowsCount(5, 5, 2))

        self.step.genStep("Verify flow count 'Asymmetric' is updated.")
        self.__verifyFlowsCount([0, 1, 2, 2])

        self.step.genStep("Modify Route Policies, keep flows running, set Destination for tcp flow with [pass-through] on the local appliance.")
        ApplianceSession(ApMgmGlobals.getAppliance()).execute("route-map map1 20 set pass-through shaped")

        self.step.genStep("Verify flow count 'Stale' is updated.")
        assert_true(self.cf.verifyCurrFlowsCount(5, 5, 2))
        self.__verifyFlowsCount([0, 0, 2, 2])

    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tga, self.tgb)
            pingAbort(self.tga)
            clearAllTgInfos(self.tgs_info)
            for spsession in self.spsessions:
                deleteRoutePolicies(spsession)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
