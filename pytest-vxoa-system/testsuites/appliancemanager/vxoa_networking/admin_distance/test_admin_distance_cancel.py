import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.admin_distance,
    pytest.mark.test_admin_distance_cancel
]
class TestConfAdminDistanceCancel(unittest.TestCase):
    """
    Verify the cancel function works well in the 'Admin Distance' page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfAdminDistance()

    def test_ConfAdminDistanceCancel(self):
        self.step.genStep("Get the default data.")
        default_data = self.page.tb.data(columns = [self.page.el['table distance']])
        self.step.genInfo("default_data===%s" %default_data)

        self.step.genStep("Updated the values for every type")
        conf_data = []
        for i in range(0,7):
            f = random.randint(20, 40)
            self.page.tb.set(row=i+1, value={self.page.el['table distance']: f})
            conf_data.append([str(f)])
            self.step.genInfo("conf_data==%s" % conf_data)

        time.sleep(2)
        self.page.be.button(ui_name=self.page.el['button cancel']).click(1)

        self.step.genStep("Get the UI data.")
        ui_data = self.page.tb.data(columns = [self.page.el['table distance']])
        self.step.genInfo("ui_data===%s" %ui_data)

        self.step.genStep("Verify the rest data equals to the default data")
        self.step.genInfo("applianceGet(RestURL.ADMIN_DISTANCE)===%s" %applianceGet(RestURL.ADMIN_DISTANCE))
        rest_data = self.page.parseRest(applianceGet(RestURL.ADMIN_DISTANCE))
        self.step.genInfo("rest_data===%s" %rest_data)
        assert_equal(sorted(default_data),sorted(rest_data[0]))

        self.step.genStep("Verify the UI data equals to the default data")
        assert_equal(sorted(ui_data),sorted(default_data))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
