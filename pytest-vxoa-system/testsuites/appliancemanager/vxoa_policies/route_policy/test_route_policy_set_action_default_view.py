import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_set_action_default_view
]
class TestRoutePolicySetActionDefaultView(unittest.TestCase):
    """
    VXOA-44708: [VXOA-Configuration-Route Policies] Verify the default view of Set Actions dialog
    author: jlin
    """

    def setUp(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step = StepGenerator(self.__class__.__doc__)
        resetTunnel()
        assert_true(Login().login())
        self.page = Route()

    def test_route_policy_set_action_default_view(self):
        self.step.genStep("Click Add button.")
        self.page.be.button(ui_name=self.page.el['button def_add_entry']).click()

        self.step.genStep("Open Set Action dialog.")
        self.page.tb.select(row=1, column=self.page.el['table hdr_dest'])
        self.sec_action = self.page.be.icon(attr=self.page.el['icon act_dialog']).xpath

        self.step.genStep("Verify the title is '%s'." % self.page.el['text act_title'])
        assert_true(self.page.el['text act_title'] in self.page.be.icon(attr=self.page.el['icon act_dialog']).text)

        self.step.genStep("Verify the elements is displayed correctly.")
        elements = [[self.page.el["select set_dest_type"], True, self.drive_data["dest_type"]],
                    [self.page.el["select set_dest"], True, self.drive_data["dest_default"]],
                    [self.page.el["select set_path_type"], True, self.drive_data["path_type_default"]],
                    [self.page.el["select set_path"], True, self.drive_data["path_default"]],
                    [self.page.el["select set_fall_back"], True, self.drive_data["fall_back_default"]]]
        self.verifyElementsDisplayed(elements)

        self.step.genStep("Verify the Summary text is displayed as '%s' ." % self.page.el["text summary_default"])
        assert_equal(self.page.be.icon(attr=self.page.el['icon rmse'], num=2).loc.text, self.page.el["text summary_default"])

        self.step.genStep("Change '%s' value" % self.page.el["select set_dest"])
        self.page.be.select(ui_name=self.page.el["select set_dest"], section=self.sec_action, num=2).set(self.drive_data["dest_default"][1])

        self.step.genStep("Verify the elements is displayed correctly.")
        elements = [[self.page.el["select set_dest_type"], True, self.drive_data["dest_type"]],
                    [self.page.el["select set_dest"], True, self.drive_data["dest_default"]],
                    [self.page.el["select set_path_type"], False],
                    [self.page.el["select set_path"], False],
                    [self.page.el["select set_fall_back"], False]]
        self.verifyElementsDisplayed(elements)

        summary = "Destination %s" % self.drive_data["dest_default"][1]
        self.step.genStep("Verify the Summary text is displayed as '%s' ." % summary)
        assert_equal(summary, self.page.be.icon(attr=self.page.el['icon rmse'], num=2).loc.text)


        self.step.genStep("Change '%s' to '%s'" % (self.page.el["select set_dest_type"], self.drive_data["dest_type"][1]))
        self.page.be.select(ui_name=self.page.el["select set_dest_type"], section=self.sec_action).set(self.drive_data["dest_type"][1])

        self.step.genStep("Verify the elements is displayed correctly.")
        elements = [[self.page.el["select set_dest_type"], True, self.drive_data["dest_type"]],
                    [self.page.el["select set_dest"], True, ''],
                    [self.page.el["select set_path_type"], False],
                    [self.page.el["select set_path"], False],
                    [self.page.el["select set_fall_back"], True, self.drive_data["fall_back_underlay"]]]
        self.verifyElementsDisplayed(elements)

        self.step.genStep("Verify the Summary text is displayed as '%s' ." % self.page.el["text summary_underlay"])
        assert_equal(self.page.el["text summary_underlay"], self.page.be.icon(attr=self.page.el['icon rmse'], num=2).loc.text)

        self.step.genStep("Change '%s' to '%s'" % (self.page.el["select set_dest_type"], self.drive_data["dest_type"][2]))
        self.page.be.select(ui_name=self.page.el["select set_dest_type"], section=self.sec_action).set(self.drive_data["dest_type"][2])

        self.step.genStep("Verify the elements is displayed correctly.")
        elements = [[self.page.el["select set_dest_type"], True, self.drive_data["dest_type"]],
                    [self.page.el["select set_dest"], True, ''],
                    [self.page.el["select set_path_type"], True, self.drive_data["path_type_peer"]],
                    [self.page.el["select set_path"], True, self.drive_data["path_peer"]],
                    [self.page.el["select set_fall_back"], True, self.drive_data["fall_back_peer"]]]
        self.verifyElementsDisplayed(elements)

        self.step.genStep("Verify the Summary text is displayed as '%s' ." % self.page.el["text summary_peer"])
        assert_equal(self.page.el["text summary_peer"], self.page.be.icon(attr=self.page.el['icon rmse'], num=2).loc.text)

    def verifyElementsDisplayed(self, elements):
        i = 1
        for element in elements:
            self.step.genInfo("%s is displayed: %s" % (element[0], element[1]))
            elm = self.page.be.select(ui_name=self.page.el["select set_dest"], section=self.sec_action, num=i)
            value = elm.options
            try:
                assert_equal(elm.is_displayed(), element[1])
            except AssertionError:
                elm = self.page.be.inputbox(ui_name=element[0], section=self.sec_action)
                assert_equal(elm.is_displayed(), element[1])
                value = elm.value
            if element[1] == True:
                self.step.genStep("Verify the values of %s is correctly." % element[0])
                self.step.genInfo("Exp: %s, act: %s" % (element[2], value))
                assert_equal(sorted(value), sorted(element[2]))
            i = i+1

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
