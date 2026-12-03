import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_vrrp,
    pytest.mark.test_tgvrrp_apply,
    pytest.mark.sanity_test
]
class TestTGVRRPApply(unittest.TestCase):
    """
    Verify user can apply VRRP templates.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TGVRRPApply(self):
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        spsessions = [session.Appliance(x) for x in self.sps]
        list(map(lambda x: assert_true(setSystemMode(x, 'router')), spsessions))
        list(map(lambda x: x.close(), spsessions))
        spsessions2 = [session.Appliance(x) for x in self.sps]
        list(map(lambda x: x.execute("interface wan0 vrrp %s ip %s" % (random.randint(1,255), genIpAddr()[0])), spsessions2))
        list(map(lambda x: x.close(), spsessions2))
        
        self.tgel = self.tg.be.el['gms_templates_vrrp']
        groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % groupname)
        self.tg.addTempGroup(groupname)
        
        self.step.genStep("Switch to '%s' template" % self.tg.el['link tn_vrrp'])
        self.tg.switchTemplate(self.tg.el['link tn_vrrp'])
        
        self.step.genStep("Select appliances in the tree")
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        
        self.step.genStep("Configure vrrp configurations")
        admin = random.choice(['Up', 'Down'])
        adv_timer = random.randint(1,255)
        priority = random.randint(1,254)
        preemption = random.choice([True, False])
        auth_string = genRandomChar("alphabet", 8)
        self.step.genInfo("Admin:%s. Timer:%s. Priority:%s. Preemption:%s. AuthString:%s" % (admin,adv_timer,priority,preemption,auth_string))
        section = self.tg.be.icon(attr=self.tgel['icon input_section']).xpath
        self.tg.be.select(ui_name=self.tgel['select admin'], section=section).set(admin)
        self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=section, axes='following-sibling').set(adv_timer)
        self.tg.be.inputbox(ui_name=self.tgel['inputbox priority'], section=section, axes='following-sibling').set(priority)
        self.tg.be.checkbox(ui_name=self.tgel['checkbox preemption'], section=section).set(preemption)
        self.tg.be.inputbox(ui_name=self.tgel['inputbox auth_string'], section=section, axes='following-sibling').set(auth_string)
        
        self.step.genStep("Apply the template")
        msg = self.tg.applyTemp(self.tg.el["link tn_vrrp"])
        assert_equal(self.tgel["text apply_msg"], msg[self.sps[0]['name'].upper()][self.tg.el['link tn_vrrp']])
        assert_equal(self.tgel["text apply_msg"], msg[self.sps[1]['name'].upper()][self.tg.el['link tn_vrrp']])
        
        self.step.genStep("Verify configurations")
        rest_dict1 = applianceGet(RestURL.VRRP, 'no')
        rest_dict2 = applianceGet(RestURL.VRRP, 'yes')
        self.step.genInfo("rest1:%s. rest2:%s" % (rest_dict1,rest_dict2))
        assert_equal(admin, rest_dict1[0]['enable'])
        assert_equal(admin, rest_dict2[0]['enable'])
        assert_equal(adv_timer, rest_dict1[0]['adv_timer'])
        assert_equal(adv_timer, rest_dict2[0]['adv_timer'])
        assert_equal(priority, rest_dict1[0]['priority'])
        assert_equal(priority, rest_dict2[0]['priority'])
        assert_equal(preemption, rest_dict1[0]['preempt'])
        assert_equal(preemption, rest_dict2[0]['preempt'])
        assert_equal(auth_string, rest_dict1[0]['auth'])
        assert_equal(auth_string, rest_dict2[0]['auth'])
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsessions = [session.Appliance(x) for x in self.sps]
            list(map(lambda x: assert_true(setSystemMode(x, 'bridge')), spsessions))
            list(map(lambda x: x.close(), spsessions))
