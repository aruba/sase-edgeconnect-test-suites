import lab_credentials
import pytest
from api.common.gms_dependency import *
import logging
import time
import pdb

sourceIps = (lab_credentials.get('ip_0039') + '/24,' + lab_credentials.get('ip_0040') + '/24,' + lab_credentials.get('ip_0042') + '/24,' + lab_credentials.get('ip_0043') + '/24,' + lab_credentials.get('ip_0048') + '/24,' + lab_credentials.get('ip_0049') + '/24,' + lab_credentials.get('ip_0050') + '/24,' + lab_credentials.get('ip_0051') + '/24,' + lab_credentials.get('ip_0052') + '/24,' + lab_credentials.get('ip_0053') + '/24,' + lab_credentials.get('ip_0054') + '/24,' + lab_credentials.get('ip_0055') + '/24,' + lab_credentials.get('ip_0056') + '/24,' + lab_credentials.get('ip_0057') + '/24,' + lab_credentials.get('ip_0058') + '/24,' + lab_credentials.get('ip_0059') + '/24,' + lab_credentials.get('ip_0060') + '/24,' + lab_credentials.get('ip_0061') + '/24,' + lab_credentials.get('ip_0062') + '/24,' + lab_credentials.get('ip_0063') + '/24,' + lab_credentials.get('ip_0064') + '/24,' + lab_credentials.get('ip_0065') + '/24,' + lab_credentials.get('ip_0066') + '/24,' + lab_credentials.get('ip_0067') + '/24,' + lab_credentials.get('ip_0068') + '/24,' + lab_credentials.get('ip_0069') + '/24,' + lab_credentials.get('ip_0070') + '/24,' + lab_credentials.get('ip_0071') + '/24,' + lab_credentials.get('ip_0072') + '/24,' + lab_credentials.get('ip_0073') + '/24,' + lab_credentials.get('ip_0074') + '/24,' + lab_credentials.get('ip_0075') + '/24,' + lab_credentials.get('ip_0076') + '/24,' + lab_credentials.get('ip_0077') + '/24,' + lab_credentials.get('ip_0078') + '/24,' + lab_credentials.get('ip_0079') + '/24,' + lab_credentials.get('ip_0080') + '/24,' + lab_credentials.get('ip_0081') + '/24,' + lab_credentials.get('ip_0082') + '/24,' + lab_credentials.get('ip_0083') + '/24,' + lab_credentials.get('ip_0084') + '/24,' + lab_credentials.get('ip_0085') + '/24,' + lab_credentials.get('ip_0086') + '/24,' + lab_credentials.get('ip_0087') + '/24,' + lab_credentials.get('ip_0088') + '/24,' + lab_credentials.get('ip_0089') + '/24,' + lab_credentials.get('ip_0090') + '/24,' + lab_credentials.get('ip_0091') + '/24,' + lab_credentials.get('ip_0092') + '/24,' + lab_credentials.get('ip_0093') + '/24')
logger = logging.getLogger(__name__)

pytestmark = [
    pytest.mark.systemtestworking,
    pytest.mark.systemtest_gms,
    pytest.mark.test_gms_template_UDA_EK
]
class TestGmsMaximumTemplateUDA(unittest.TestCase):
    """
    Verify App name, maximum UDA templates with modified parameters
    author: ekundel
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        logger.info("************ Testing adding UDAs using templates")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.checkbox = self.drive_data["checkbox"][0]
        self.menu = Menu()
        tabnav = TabNav()
        tabnav.switch(self.checkbox)
        time.sleep(2)

    def test_templateGroupsUDAValidation(self):
        groupName = self.drive_data["groupName"][0]
        maxEntries = int(self.drive_data["numberOfEntries"][0])
        totalApps = int(self.drive_data["totalApps"][0])
        rulesPerApp = maxEntries/totalApps
        apply_templates = self.drive_data["buttons"][5]
        bt_close = self.drive_data["buttons"][8]
        bt_apply = self.drive_data["buttons"][9]

        # if ports are not 0 then max entries in templates are 200
        if maxEntries > 200:
            portRange = '0'
            
        temp = self.drive_data["templates"][0]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg = TemplateGroups()
        self.tg.switchTemplate(temp)
        el = self.tg.be.el['gms_templates_uda']

        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1]) 
        self.menu.select(self.checkbox)
        
        # remove previous template if it exists
        self.step.genStep("Check and remove existing template '%s'" % groupName)
        tGroupList = self.tg.TempGroupList()
        if groupName in tGroupList:
            self.tg.switchTempGroup(groupName)
            self.tg.button(self.drive_data["buttons"][1],"click")
            self.tg.button(self.drive_data["buttons"][10],"click")
        # Create new template
        app = 0
        saveAs = 1
        #pdb.set_trace()
        while app < totalApps:
            rule = 0
            # change the app names if its a rule
            self.step.genStep("Add {0} apps and {1} rules per app, modify UDA parameters".format(totalApps, rulesPerApp))
            logger.info("Add {0} apps and {1} rules per app, modify UDA parameters".format(totalApps, rulesPerApp))
            while rule < rulesPerApp:
                self.step.genStep("Add a new rule")
                self.tg.be.button(ui_name=el['button add_rule']).click()

                rName = 'appRule{0}{1}'.format(app,rule)
                rIdx =  rule + app*rulesPerApp
                self.step.genStep("Add app: {0}, rule: {1}, UDA: {2}, idx: {3}".format(app, rule, rName, rIdx))
                logger.info("Add app: {0}, rule: {1}, UDA: {2}, idx: {3}".format(app, rule, rName, rIdx))
                priority = rIdx*10+1000 # track itterations of rule and app loops
                protocol = 'tcp'
                dscp = 'be'
                vlan_id = str(random.randint(1, 4096))
                ports = str(random.randint(1, 65535)) # self.drive_data["portRange"][0]
                src_ip = self.drive_data["sourceIps"][0] 
                des_ip = self.drive_data["destIps"][0]

                tcp_data = [priority, rName, protocol, src_ip, des_ip, ports, dscp, vlan_id]
                self.tg.tb.set(value=tcp_data)

                rule += 1
                self.SaveTemplate(saveAs)
                if saveAs: # after 1st Save As only need to hit Save
                    saveAs = 0
            app += 1

        self.step.genStep("Select the other appliance of testbed.")
        other_app = ApMgmGlobals.getOtherAppliance()
        other_app_node_name = test_app = other_app['mgmt_addr'] + ' ' + '(' + other_app['name'].upper() + ')'
        DynaTree().select(test_app)
        #tree.select(tree.el['link tree_root'])
        #applist = tree.getAppliances()
        self.tg.selectTemplates([temp]) # User Defined Apps check box

        self.step.genStep("Apply the template %s" % groupName)
        self.tg.button(apply_templates, 'click')
        self.tg.applyDialogButton(bt_apply)
        self.tg.waitApplyButtonClickable(30)
        success_status = self.tg.be.el['gms_templates_uda']['text apply_msg']
        assert_equal(success_status, self.tg.getApplyStatus()[test_app]['User Defined Apps'])
        self.tg.applyDialogButton(bt_close)
            
        # Get the current template with rest API 
        self.step.genStep("Get the template from Rest URL")
        app1_rest = getUserAppsByRestURL('other_app')            
        logger.info("App by rest: {0}".format(app1_rest))
        if len(app1_rest) >= maxEntries: 
            assert_true(1)
        else:
            assert_true(0)
        
    def SaveTemplate(self, saveAs):
        # Save Template
        time.sleep(1)
        groupName = self.drive_data["groupName"][0]
        tGroupList = self.tg.TempGroupList()
        if saveAs and groupName not in tGroupList:  # periodic save
            self.tg.button(self.drive_data["buttons"][3],"click") #"Save As" button
            self.tg.inputTempGroupName(groupName)
            self.tg.clickCreateTgBtn(self.drive_data["buttons"][2]) #"OK" button
        else:    
            self.tg.button(self.drive_data["buttons"][2],"click")

        
    def tearDown(self):

        try:
            self.step.genStep("Delete templates")
            self.tg.delTempGroup() # deletes all templates except default
            time.sleep(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            time.sleep(1)
