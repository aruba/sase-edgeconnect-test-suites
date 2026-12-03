import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicyMonitorUser,
    pytest.mark.monitoruser
]
class TestRoutePolicyMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to Route Policy page
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
            
    def test_routePolicyMonitorUser(self):
        route = Route()
        els = dict(list(route.ens.items()) + list(route.be.el["vxoa_conf_route_policy"].items()))
        raw_rest = route.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))
        table_data = route.tb.data([''], False)
        rest_data = raw_rest[raw_rest['Active Map']]
        assert_true(assertRecordsEqual(table_data, rest_data))
        
        self.step.genStep("Add a new rule")
        route.be.button(ui_name=els["button add_rule"]).click()
        
        self.step.genStep("Click Apply")
        route.be.button(ui_name=els["button apply"]).click()
        
        self.step.genStep("Verify alert '%s' is displayed" % els["text alert_no_permission"])
        assert_true(route.be.text(ui_name=els["text alert_no_permission"]).is_displayed())
        
        self.step.genStep("Verify changes are not applied")
        raw_rest = route.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))
        rest_data = raw_rest[raw_rest['Active Map']]
        assert_true(assertRecordsEqual(table_data, rest_data))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
