import pytest
from api.common.gms_dependency import *
from api.common.gms_apmgm_dependency import *
from api.common.globals import ApMgmGlobals
import time
import random
import logging
import pdb
logger = logging.getLogger(__name__)

pytestmark = [
    pytest.mark.systemtestttttttt,
    pytest.mark.test_template_clear_EK
]
class TestGmsClearTemplateGroups(unittest.TestCase):
    """
    Verify user can add/update/delete groups
    author: ekundel
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        logger.info("************ Testing clearing groups or acls with templates")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        viewmenu = self.drive_data["viewmenu"][0]
        self.checkbox = self.drive_data["checkbox"][0]
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1]) 
        menu.select(self.checkbox)
        self.tabnav = TabNav()
        self.tabnav.switch(self.checkbox)
       
    def test_template_clear(self):
        pdb.set_trace()
        for template in self.drive_data["clearingtemp"]: 
            if template == 'Application Groups':
                groupName = "clearingGroups"
                self.els = self.tg.be.el['gms_templates']
            if template == 'Acls':
                groupName = "clearingAcls"
                #self.tg = TemplateGroupsGms()
                #self.els = self.tg.be.el['gms_template_acls']
                self.tg = TemplateGroups()
                self.els = self.tg.be.el['gms_templates']

            tg = self.tg
            els = self.els

            # remove previous template if it exists
            tGroupList = self.tg.TempGroupList()
            if groupName in tGroupList:
                self.tg.switchTempGroup(groupName)
                self.tg.be.button(ui_name = self.els['button deletetg']).click(2)
                self.tg.be.button(ui_name = self.els['button delete'], section = self.els['section deletetg']).click(2)

            # make an empty template
            self.step.genStep("Create a new template group %s" % groupName)
            tg.be.button(ui_name = els['button new_group']).click(2)
            tg.be.inputbox(ui_name = els['inputbox tg_name']).set(groupName)
            tg.be.button(ui_name = els['button save'], section = els['section createtg']).click(5)
                
            if template == 'Application Groups':
                self.step.genStep("Switch to %s template." % els['link tn_app_groups'])
                tg.switchTemplate(els['link tn_app_groups'])
                time.sleep(2)
                #remove any default groups
                curr_groups = tg.getGridData(icon_cols=[2])        
                tg.clickGridCell([len(curr_groups)-1, 2])
            elif template == 'Acls':
                self.step.genStep("Switch to %s template." % els['link tn_acls'])
                tg.switchTemplate(els['link tn_acls'])
                time.sleep(2)

            #Select replace radio button
            self.step.genStep("Enable Radio 'Replace'")
            tg.be.radiobutton(ui_name=els['radiobutton replace'], axes='preceding-sibling').set()

            # Save template
            tg.be.button(ui_name = els['button save']).click(4)
                
            # select the devices to send templates to
            self.step.genStep('Select the appliance we added ACLs on it from the tree.')
            app = ApMgmGlobals().getAppliance()
            app = app['mgmt_addr'] + " (" + app['name'].upper() + ")"
            DynaTreeGms().select(app)

            app2 = ApMgmGlobals.getOtherAppliance()
            app2 = app2['mgmt_addr'] + " (" + app2['name'].upper() + ")"
            DynaTreeGms().select(app2)
        
            self.step.genStep("Enable the Application Groups template checkbox, click 'Apply Templates' and apply the the template")
            tg.selectTemplates([els["link tn_app_groups"]])
            tg.be.button(ui_name = els["button apply_templates"]).click(2)
            tg.be.button(ui_name = els["button apply"]).click()
            tg.be.button(ui_name = els["button close"]).click()
                
        
    def clearTemplateGroups(self):
        retVal = 0
        self.tg = TemplateGroups()
        self.els = self.tg.be.el['gms_templates']
        tg = self.tg
        els = self.els

        groupName = "clearingGroups"
        # remove previous template if it exists
        tGroupList = self.tg.TempGroupList()
        if groupName in tGroupList:
            self.tg.switchTempGroup(groupName)
            self.tg.be.button(ui_name = self.els['button deletetg']).click(2)
            self.tg.be.button(ui_name = self.els['button delete'], section = self.els['section deletetg']).click(2)
           

        # make an empty template
        self.step.genStep("Create a new template group %s" % groupName)
        tg.be.button(ui_name = els['button new_group']).click(2)
        tg.be.inputbox(ui_name = els['inputbox tg_name']).set(groupName)
        tg.be.button(ui_name = els['button save'], section = els['section createtg']).click(5)
        
        self.step.genStep("Switch to %s template." % els['link tn_app_groups'])
        tg.switchTemplate(els['link tn_app_groups'])
        time.sleep(2)

        #remove any default groups
        curr_groups = tg.getGridData(icon_cols=[2])        
        tg.clickGridCell([len(curr_groups)-1, 2])

        pdb.set_trace()
        #Select replace radio button
        self.step.genStep("Enable Radio 'Replace'")
        tg.be.radiobutton(ui_name=els['radiobutton replace'], axes='preceding-sibling').set()
        
        # Save template
        tg.be.button(ui_name = els['button save']).click(4)

        # select the devices to send templates to
        self.step.genStep('Select the appliance we added ACLs on it from the tree.')
        app = ApMgmGlobals().getAppliance()
        app = app['mgmt_addr'] + " (" + app['name'].upper() + ")"
        DynaTreeGms().select(app)

        app2 = ApMgmGlobals.getOtherAppliance()
        app2 = app2['mgmt_addr'] + " (" + app2['name'].upper() + ")"
        DynaTreeGms().select(app2)
        
        self.step.genStep("Enable the Application Groups template checkbox, click 'Apply Templates' and apply the the template")
        tg.selectTemplates([els["link tn_app_groups"]])
        tg.be.button(ui_name = els["button apply_templates"]).click(2)
        tg.be.button(ui_name = els["button apply"]).click()
        tg.be.button(ui_name = els["button close"]).click()
                
        retVal = 1
        assert_true(retVal)
        return retVal


    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
