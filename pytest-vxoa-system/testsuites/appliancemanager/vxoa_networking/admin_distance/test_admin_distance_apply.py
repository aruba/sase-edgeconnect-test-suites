import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.admin_distance,
    pytest.mark.test_admin_distance_apply
]
class TestConfAdminDistanceApply(unittest.TestCase):
    """
    Verify the apply function works well in the 'Admin Distance' page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfAdminDistance()

    def test_ConfAdminDistanceApply(self):
        self.step.genStep("Updated the values for every type")
        conf_data = []
        for i in range(0,7):
            f = random.randint(20, 40)
            self.page.tb.set(row=i+1, value={self.page.el['table distance']: f})
            conf_data.append([str(f)])
            self.step.genInfo("conf_data==%s" % conf_data)

        time.sleep(2)
        self.page.be.button(ui_name=self.page.el['button apply']).click(1)
        self.page.waitWaitingDialogInvisiable()

        self.step.genStep("Click the 'refresh' button, and then get the UI data.")
        self.page.be.button(ui_name=self.page.el['button refresh']).click(2)
        ui_data = self.page.tb.data(columns = [self.page.el['table distance']])
        self.step.genInfo("ui_data===%s" %ui_data)

        self.step.genStep("Verify the rest data equals to the testing data")
        self.step.genInfo("applianceGet(RestURL.ADMIN_DISTANCE)===%s" %applianceGet(RestURL.ADMIN_DISTANCE))
        rest_data = self.page.parseRest(applianceGet(RestURL.ADMIN_DISTANCE))
        self.step.genInfo("rest_data===%s" %rest_data)
        assert_equal(sorted(conf_data), sorted(rest_data[0]))

        self.step.genStep("Verify the rest data equals to the UI data")
        assert_equal(sorted(ui_data), sorted(rest_data[0]))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
