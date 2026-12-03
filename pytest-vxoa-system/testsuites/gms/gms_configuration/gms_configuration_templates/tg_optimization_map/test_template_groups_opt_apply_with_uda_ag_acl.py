import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.TestTGOptApplyWithReferencedUdaAppgrpAcl
]
class TestTGOptApplyWithReferencedUdaAppgrpAcl(unittest.TestCase):
    """
    sel-1420:Verify Opt Policies template with referenced UDA, App Group, ACL could be applied to appliace
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.sp)
        tree = DynaTree()
        tree.select("%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper()))
        self.opt_prompt = self.drive_data['success_prompt_reference'][0]
    
    def test_TGOptApplyWithReferencedUdaAppgrpAcl(self):
        uda_el = self.tg.be.el['gms_templates_uda']
        ag_el = self.tg.be.el['gms_templates_appgroups']
        acl_el = self.tg.be.el['gms_template_acls']
        opt_el = self.tg.be.el['gms_templates_opt_policies']
        self.tg_el = self.tg.be.el['gms_templates']
        temp = genRandomChar("alphabet", 8)
        uda = genRandomChar("alphabet", 8)
        ag = genRandomChar("alphabet", 8)
        self.temps = [self.tg_el["link tn_uda"], self.tg_el["link tn_app_groups"], self.tg_el["link tn_acls"], self.tg_el["link tn_opt_policies"]]
        self.step.genStep("Create a new template group '%s'" % temp)
        self.tg.addTempGroup(temp)
        
        # User Defined Applications
        self.step.genStep("Switch to '%s' template" % self.temps[0])
        self.tg.switchTemplate(self.temps[0])
        
        self.step.genStep("Enable radio 'Replace' and add a new entry for UDA.")
        self.tg.be.radiobutton(ui_name=uda_el['radiobutton replace'], axes='preceding',ignore_hidden=True).set(True)
        self.tg.be.button(ui_name=uda_el['button add_rule']).click()
        self.tg.tb.set(value={uda_el['table application']:uda})
        uda_ui = self.tg.tb.data(columns=[''], included=False)
        
        # Application Groups
        self.step.genStep("Switch to '%s' template" % self.temps[1])
        self.tg.switchTemplate(self.temps[1])
        
        self.step.genStep("Enable radio 'Replace' and add a new entry for Application Groups.")
        self.tg.be.radiobutton(ui_name=ag_el['radiobutton replace'], axes='preceding',ignore_hidden=True).set(True)
        self.tg.be.button(ui_name=ag_el['button add_group']).click()
        self.tg.tb.set(value={ag_el['table hdr_grpname']:ag})
        self.tg.tb.select(column=ag_el['table hdr_apps'])
        self.tg.be.button(ui_name=ag_el['button select_opts']).click()
        self.tg.be.text(ui_name=ag_el['text unselect_all_app'],ignore_hidden=True).click()
        self.tg.be.checkbox(ui_name=uda,ignore_hidden=True).set(True)
        ag_ui = self.tg.tb.data(columns=[''], included=False)
        ag_ui = [[x[0], ",".join(sorted(x[1].split(",")))] for x in ag_ui]
        
        # Access Lists
        self.step.genStep("Switch to '%s' template" % self.temps[2])
        self.tg.switchTemplate(self.temps[2])
        
        self.step.genStep("Enable radio 'Replace' and add 2 new entries for ACLs.")
        self.step.genStep("Entry #1: Reference the newly added uda.")
        self.step.genStep("Entry #2: Reference the newly added app group.")
        cur_acl = self.tg.be.select(section=self.tg.be.icon(attr=self.tg_el['icon temp_cont']).xpath).value
        self.tg.be.radiobutton(ui_name=acl_el['radiobutton replace'], axes='preceding',ignore_hidden=True).set(True)
        self.tg.be.button(ui_name=acl_el['button add_rule']).click()
        self.tg.tb.set(value={acl_el['table hdr_match_criteria']:"Application %s" % uda})
        self.tg.be.button(ui_name=acl_el['button add_rule']).click()
        self.tg.tb.set(value={acl_el['table hdr_match_criteria']:"Application %s" % ag})
        acl_ui = self.tg.tb.data(columns=[''], included=False)
        
        # Optimization Policies
        self.step.genStep("Switch to '%s' template" % self.temps[3])
        self.tg.switchTemplate(self.temps[3])
        
        self.step.genStep("Enable radio 'Replace' and add 3 new entries for Route Policies.")
        self.step.genStep("Entry #1: Reference the newly added uda.")
        self.step.genStep("Entry #2: Reference the newly added app group.")
        self.step.genStep("Entry #3: Reference the newly added acl.")
        self.tg.be.radiobutton(ui_name=self.tg_el['radiobutton replace'], axes='preceding',ignore_hidden=True).set(True)
        cur_opt = self.tg.be.select(section=self.tg.be.icon(attr=self.tg_el['icon temp_cont']).xpath).value
        self.tg.be.button(ui_name=opt_el['button add_rule']).click()
        self.tg.tb.set(value={opt_el['table match_criteria']:"Application %s" % uda})
        self.tg.be.button(ui_name=opt_el['button add_rule']).click()
        self.tg.tb.set(value={opt_el['table match_criteria']:"Application %s" % ag})
        self.tg.be.button(ui_name=opt_el['button add_rule']).click()
        self.tg.tb.set(value={opt_el['table match_criteria']:"ACL %s" % cur_acl})
        opt_ui = self.tg.tb.data(columns=['',opt_el['table tcp_accel_details']], included=False)
        
        # Apply templates and verify the results
        self.step.genStep("Apply the templates %s." % self.temps)
        status = self.tg.applyTemp(self.temps)
        self.step.genStep("Verify the templates are applied successfully by checking the returned message.")
        self.step.genInfo(status)
        assert_equal(status[self.sp['name'].upper()][self.temps[0]], uda_el['text apply_msg'])
        assert_equal(status[self.sp['name'].upper()][self.temps[1]], ag_el['text apply_msg'])
        assert_equal(status[self.sp['name'].upper()][self.temps[2]], acl_el['text apply_msg'])
        assert_equal(status[self.sp['name'].upper()][self.temps[3]], self.opt_prompt)
        
        self.step.genStep("Verify the changes of templates are applied to appliance by checking the related REST data.")
        uda_rest = self.tg.parseUDA(applianceGet(RestURL.USER_APPS))
        ag_rest = self.tg.parseAppGroupsRest(applianceGet(RestURL.USER_APP_GROUPS))
        ag_rest = [[x[0], ",".join(x[1])] for x in ag_rest]
        acl_rest = self.tg.parseAclsRest(applianceGet(RestURL.ACLS))[cur_acl]
        opt_rest = self.tg.parseOptRest(applianceGet(RestURL.OPTIMIZATION_MAPS))[cur_opt]
        self.step.genInfo("UDA, UI: %s, REST: %s." % (uda_ui, uda_rest))
        self.step.genInfo("App Group, UI: %s, REST: %s." % (ag_ui, ag_rest))
        self.step.genInfo("ACL, UI: %s, REST: %s." % (acl_ui, acl_rest))
        self.step.genInfo("Opt, UI: %s, REST: %s." % (opt_ui, opt_rest))
        assert_true(assertRecordsEqual(uda_ui, uda_rest))
        assert_true(assertRecordsEqual(ag_ui, ag_rest))
        assert_true(assertRecordsEqual(acl_ui, acl_rest))
        list(map(lambda x: assert_true(x in opt_rest), opt_ui))
    
    def tearDown(self):
        try:
            temp = genRandomChar("alphabet", 8)
            self.tg.addTempGroup(temp)
            for template in self.temps:
                self.tg.switchTemplate(template)
                self.tg.be.radiobutton(ui_name=self.tg_el['radiobutton replace'], axes='preceding',ignore_hidden=True).set(True)
            self.tg.applyTemp(self.temps)
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.close()
            Sel().quit()
