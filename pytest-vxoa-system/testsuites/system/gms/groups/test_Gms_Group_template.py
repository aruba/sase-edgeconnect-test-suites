import pytest
from api.common.gms_dependency import *
import time
import logging
import random
import pdb

logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.systemtestworking,
    pytest.mark.systemtest_gms,
    pytest.mark.test_gms_template_groups_EK
]
class TestGmsMaximumTemplateGroups(unittest.TestCase):
    """
    Verify user can add/update/delete groups
    author: ekundel
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        logger.info("************ Testing adding application groups via GMS templates")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        Login().login()
        self.checkbox = self.drive_data["checkbox"][0]

        #self.menu = Menu()
        #self.tabnav = TabNav()
        #self.tabnav.switch(self.checkbox)
       
        self.menu = Menu()
        self.tgs_info = createAllTgInfos()
        tree = DynaTree()
        self.appliance = tree.getAppliances()[0]
        tree.select(self.appliance)
        self.tabnav = TabNav()
       
       
    def test_template_groups(self):
        self.tg = TemplateGroups()
        self.els = self.tg.be.el['gms_templates']
        self.ag_els = self.tg.be.el['gms_templates_appgroups']
        tg = self.tg
        els = self.els
        ag_els = self.ag_els

        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1]) 
        self.menu.select(self.checkbox)

        groupName = self.drive_data["groupName"][0]
        totalGroups = int(self.drive_data["totalGroups"][0])
        appsPerGroup = int(self.drive_data["appsPerGroup"][0])
        #pdb.set_trace()

        # remove previous template if it exists
        tGroupList = self.tg.TempGroupList()
        if groupName in tGroupList:
            self.tg.switchTempGroup(groupName)
            self.tg.be.button(ui_name = self.els['button deletetg']).click(2)
            self.tg.be.button(ui_name = self.els['button delete'], section = self.els['section deletetg']).click(2)
           
        self.step.genStep("Create a new template group %s" % groupName)
        tg.be.button(ui_name = els['button new_group']).click(2)
        tg.be.inputbox(ui_name = els['inputbox tg_name']).set(groupName)
        tg.be.button(ui_name = els['button save'], section = els['section createtg']).click(5)

        
        self.step.genStep("Switch to %s template." % els['link tn_app_groups'])
        tg.switchTemplate(els['link tn_app_groups'])
        time.sleep(5)

        self.step.genStep("Change the applications in the group")
        orig_groups = tg.getGridData(icon_cols=[2])
        tg.clickGridCell([len(orig_groups)-1, 1])
        allApps = tg.getAllAppsList()
        maxApp = len(allApps)
        addedGroups = []

        curr_groups = tg.tb.data()
        self.step.genStep("Delete the application group")
        tg.tb.delete(row = len(curr_groups))

        self.step.genStep("Add application groups")       
        group = 0
        while group < totalGroups:
            logger.info("******** Enter group {0}".format(group))
            tg.be.button(ui_name = els['button add_group']).click(2)
            curr_groups = tg.tb.data()

            tg.tb.select(row=len(curr_groups),column = ag_els['table hdr_apps'])
            tg.be.button(ui_name = ag_els['button select_opts']).click()
            
            # Add applications
            # i f appsPerGroup = 0 then select all built in apps
            if appsPerGroup:
                sel_apps = random.sample(tg.getAllAppsList(),appsPerGroup)
                sel_apps.sort()
                tg.be.text(ui_name = ag_els['text unselect_all_app']).click()
                for app in sel_apps:
                    tg.be.checkbox(ui_name = app, section = ag_els['section builtin_apps']).set(True)

            else:
                tg.be.text(ui_name = els['text select_all_app']).click()

            tg.be.button(ui_name = els['button save']).click(3)
            try:
                grpAdded = tg.getGridData(icon_cols=[2])[-1]
            except:
                self.step.genStep("getGridData exception".format(grpAdded))

            addedGroups.append(grpAdded)
            group += 1            

        curr_groups = tg.tb.data()
        totalApps = len(curr_groups)
        retVal = 0
        curApps = 0  
        cnt = 0        
        for app in curr_groups:
            if app[1] in addedGroups[cnt][1]:
                curApps += 1
            cnt += 1
        if curApps == totalApps:
            retVal = 1
        assert_true(retVal)



    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            time.sleep(1)
