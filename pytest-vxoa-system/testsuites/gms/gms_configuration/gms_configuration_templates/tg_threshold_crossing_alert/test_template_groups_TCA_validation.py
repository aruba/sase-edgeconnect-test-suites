import pytest
from api.common.gms_dependency import *
import re,random,time
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_threshold_crossing_alert,
    pytest.mark.test_template_groups_TCA_validation
]
class TestTemplateGroupsTCAValidation(unittest.TestCase):
    """
    Verify Raising Raise & Raising Clear, Falling Raise & Falling Clear Validations
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        time.sleep(2)
        
    def __checkValidation(self,row):
        #Falling-Raise	<=	Falling-Clear	<=	Rising-Raise
        #Falling-Raise	<=	Rising-Clear	<=	Rising-Raise
        neg_values = {self.el['table rising_raise']: [random.randint(0,list(self.rc.values())[0]-1), random.randint(min(list(self.rc.values())[0],list(self.fc.values())[0])+1,max(list(self.rc.values())[0],list(self.fc.values())[0])-1)],
                    self.el['table rising_clear']: [random.randint(list(self.fr.values())[0]-10, list(self.fr.values())[0]-1), random.randint(list(self.rr.values())[0]+1, list(self.rr.values())[0]+10)],
                    self.el['table falling_raise']: [random.randint(min(list(self.rc.values())[0],list(self.fc.values())[0])+1,max(list(self.rc.values())[0],list(self.fc.values())[0])-1),random.randint(list(self.fc.values())[0]+1,100)],
                    self.el['table falling_clear']: [random.randint(list(self.fr.values())[0]-10, list(self.fr.values())[0]-1), random.randint(list(self.rr.values())[0]+1, list(self.rr.values())[0]+10)]}
        for cell in list(neg_values.keys()):
            if self.default_value[row][0].endswith('%'):
                neg_values[cell].extend(negValue("number",[0,100]))
            else:
                nv = negValue("number",[0,0])
                nv.remove(nv[1])
                neg_values[cell].extend(nv)
            
        for cell in list(neg_values.keys()):
            self.step.genInfo("Verify that the valid range of '%s'." % str(cell))
            if self.tg.tb.select(column=cell)['editable']:
                original_val = self.tg.be.inputbox(section=self.tg.tb.select(column=cell)['xpath']).value
                for val in neg_values[cell]:
                    self.tg.tb.set(value={cell:val})
                    if not self.tg.be.icon(attr=self.tg.be.el['common_element']['icon global_msg'],comment='Error Message').is_displayed():
                        self.tg.be.button(ui_name=self.tg.el['button save'],section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel'],comment='Template control panel').xpath).click(1) 
                    assert_true(self.tg.be.icon(attr=self.tg.be.el['common_element']['icon global_msg'],comment='Error Message').is_displayed())
                self.tg.tb.set(value={cell:original_val})
            else:
                self.step.genInfo("'%s' is not editable." % str(cell))
                continue

    def test_templateGroupsTCAValidation(self):
        self.el = self.tg.be.el['gms_templates_tca']
        groupname = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(groupname)
        
        temp = self.tg.el["link tn_tca"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)
        
        self.default_value = self.tg.tb.data(columns=self.el['table rising_raise'])

        self.step.genStep("Verify that the logical relation of 'Rising-Raise', 'Rising-Clear', 'Falling-Raise' and 'Falling-Clear'")
        for row in range(len(self.default_value)):
            self.step.genInfo("Test value initializtion")
            self.rr = {self.el['table rising_raise']:80}
            self.rc = {self.el['table rising_clear']:80}
            self.fr = {self.el['table falling_raise']:40}
            self.fc = {self.el['table falling_clear']:60}
            
            for val in [self.fc,self.fr,self.rc,self.rr]:
                if row != 1:
                    if self.tg.tb.select(row=row+1,column=list(val.keys())[0])['editable']:
                        self.tg.tb.set(value=val)
                    else:
                        val[list(val.keys())[0]] = int(re.match(r'^(\d+)',self.tg.tb.select(column=list(val.keys())[0])['loc'].text).group(1))
            if row != 1:
                self.__checkValidation(row)

    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
