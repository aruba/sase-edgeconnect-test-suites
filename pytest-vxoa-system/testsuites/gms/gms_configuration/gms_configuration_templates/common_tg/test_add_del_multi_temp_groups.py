import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.common_tg,
    pytest.mark.test_add_del_multi_temp_groups
]
class TestAddDelMultiTempGroups(unittest.TestCase):
    """
    Verify multiple groups can be created & deleted by clicking "New Group" & "Delete Group" buttons
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.step.genStep('Open "Templates" tab.')
        menu = Menu()
        self.tg = TemplateGroups()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])

    def test_addDelMultiTempGroups(self):
        tg = self.tg
        for i in range(10):
            groupname = genRandomChar("alphabet", 8)
            self.step.genStep("Create  new template group(%s)." % groupname)
            tg.addTempGroup(groupname)
            self.step.genStep("Verify that the new group(%s) is in the 'Template Group' list." % groupname)
            assert_true(groupname in tg.be.select(section=tg.be.icon(attr=tg.el['icon temp_control_panel']).xpath).options)
        tgs = tg.be.select(section=tg.be.icon(attr=tg.el['icon temp_control_panel']).xpath).options
        tgs.remove(tg.el['default_temp_group'])
        self.step.genStep("Delete all new created groups")
        tg.delTempGroup()

        self.step.genStep("Verify all non-default templat groups have been deleted")
        tgs_left = tg.be.select(section=tg.be.icon(attr=tg.el['icon temp_control_panel']).xpath).options
        for newtg in tgs:
            assert_true(newtg not in tgs_left)

        self.step.genStep("Verify from GMS DB that Default Template Group has notbeen deleted")
        assert_false(isDefualtTGDeleted())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
