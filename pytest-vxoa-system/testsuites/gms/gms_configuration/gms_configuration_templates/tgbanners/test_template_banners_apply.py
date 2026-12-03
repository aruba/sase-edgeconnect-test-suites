import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgbanners,
    pytest.mark.test_template_banners_apply,
    pytest.mark.sanity_test
]
class TestTemplateBannersApply(unittest.TestCase):
    """
    Verify banners can be applied correctly.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.bn_el = self.tg.be.el["gms_templates_banners"]
        self.msg1 = genRandomChar("alphabet", 8)
        self.msg2 = genRandomChar("alphabet", 8)
        
    def test_TemplateBannersApply(self):
        groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create  new template group(%s)." % groupname)
        self.tg.addTempGroup(groupname)
        
        self.step.genStep("Switch to and select '%s' template" % self.tg.el["link tn_banners"])
        self.tg.switchTemplate(self.tg.el["link tn_banners"])
        
        self.step.genStep("Configure new banners")
        self.tg.be.textarea(ui_name=self.bn_el["textarea login_msg"], section=self.tg.be.icon(attr=self.bn_el["icon input_section"]).loc).set(self.msg1)
        self.tg.be.textarea(ui_name=self.bn_el["textarea day_msg"], section=self.tg.be.icon(attr=self.bn_el["icon input_section"]).loc).set(self.msg2)
        
        self.step.genStep("Select appliances in the tree")
        tree = DynaTree()
        tree.select(self.tg.be.el["gms_tree"]["link tree_root"])
        app_ipname = tree.getAppIPName()
        
        self.step.genStep("Apply templete")
        apply_msg = self.tg.applyTemp(self.tg.el["link tn_banners"])
        assert_equal(self.bn_el["text apply_msg"], apply_msg[app_ipname[0][1]][self.tg.el["link tn_banners"]])
        assert_equal(self.bn_el["text apply_msg"], apply_msg[app_ipname[1][1]][self.tg.el["link tn_banners"]])
        
        rest1 = applianceGet(RestURL.BANNERS, other_app='no')
        rest2 = applianceGet(RestURL.BANNERS, other_app='yes')
        assert_equal(self.msg1, rest1['issue'])
        assert_equal(self.msg2, rest1['motd'])
        assert_equal(self.msg1, rest2['issue'])
        assert_equal(self.msg2, rest2['motd'])
        
    def tearDown(self):
        try:
            self.tg.be.textarea(ui_name=self.bn_el["textarea login_msg"], section=self.tg.be.icon(attr=self.bn_el["icon input_section"]).loc).set('')
            self.tg.be.textarea(ui_name=self.bn_el["textarea day_msg"], section=self.tg.be.icon(attr=self.bn_el["icon input_section"]).loc).set('')
            self.tg.applyTemp(self.tg.el["link tn_banners"])
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
