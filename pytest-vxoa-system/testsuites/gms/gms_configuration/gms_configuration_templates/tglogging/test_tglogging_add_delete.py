import pytest
from api.common.gms_dependency import *
import random
from api.common.table import Table as NewStyleTable

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tglogging,
    pytest.mark.test_tglogging_add_delete
]
class TestTGLoggingAddDelete(unittest.TestCase):
    """
    Verify log receiver can be added and deleted correctly.
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.group_name = genRandomChar(str_type="alphabet", length=8)
        self.tg.addTempGroup(groupname=self.group_name)
        self.tg.switchTemplate(self.tg.be.el['gms_templates']['link tn_logging'])

    def test_TGLoggingAddDelete(self):
        self.table = NewStyleTable()
        self.el = self.tg.be.el['gms_templates_logging']
        self.loc_logging = self.tg.be.icon(attr=self.el['icon logging']).xpath
        el_tg = self.tg.be.el['gms_templates']
        loc_tg = self.tg.be.icon(attr=el_tg['icon temp_control_panel']).xpath
        
        ips = genIpAddr(qty = 11)
        min_severity = []
        facility = []

        opt_min_severity = self.tg.be.select(ui_name=self.el['select log_cfg_min_severity'], section=self.loc_logging).options
        for i in range(8):
            min_severity.append(opt_min_severity[random.randint(0, len(opt_min_severity)-1)])
        
        opt_facility = self.tg.be.select(ui_name=self.el['select log_fac_system'], section=self.loc_logging).options
        for i in range(8):
            facility.append(opt_facility[random.randint(0, len(opt_facility)-1)])
        
        self.step.genStep("Add Eight log receivers.")
        
        for i in range(8):
            self.__addReceivers(receiver=ips[i], min_level=min_severity[i], facility=facility[i])
        
        self.step.genStep("Verify log receivers are added successfully after Saved and Refreshed")
        table_data = self.table.data()        
        self.tg.be.button(ui_name=el_tg['button save'], section=loc_tg).click(3)
        Sel().refresh()
        time.sleep(10)
        assert_true(assertRecordsEqual(table_data, self.table.data()))

        self.step.genStep("delete two log receivers.")
        self.step.genStep("Click 'X' to delete receivers")
        self.tg.be.icon(attr=self.el['icon del_rule']).click()
        self.tg.be.icon(attr=self.el['icon del_rule']).click()
        
        self.step.genStep("Verify log receivers are added successfully after Saved and Refreshed")
        table_delete = self.table.data()
        assert_not_equal(table_delete, table_data)
        self.tg.be.button(ui_name=el_tg['button save'], section=loc_tg).click(3)
        Sel().refresh()
        time.sleep(10)
        assert_true(assertRecordsEqual(table_delete, self.table.data()))
        
        self.step.genStep("delete all log receivers.")

        rule_num = len(self.table.data())
        while  rule_num != 0:
            self.tg.be.icon(attr=self.el['icon del_rule']).click()
            rule_num -= 1

        assert_equal([], self.table.data())
        
    def __addReceivers(self, receiver, min_level, facility):
        self.tg.be.button(ui_name=self.el['button add'], section=self.loc_logging).click(1)
        self.table.set(value={self.el['table hdr_receiver']:receiver})
        self.table.set(value={self.el['table hdr_min_level']:min_level})
        self.table.set(value={self.el['table hdr_facility']:facility})
        assert_true([receiver, min_level, facility, ''] in self.table.data())
        
        
    def tearDown(self):
        try:
            self.tg.delTempGroup(groupnames=self.group_name)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
