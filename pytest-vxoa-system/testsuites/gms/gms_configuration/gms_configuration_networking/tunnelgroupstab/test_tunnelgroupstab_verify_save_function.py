import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_verify_save_function
]
class TestTunnelGroupstabVerifySaveFunction(unittest.TestCase):
    """
    Verify save functions under Tunnel Groups page 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)
        
    def add_tunnel(self):
        self.step.genStep("input a valid tunnal group name and add it")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())
        
    def test_TunnelGroupstab_Verify_Save_Function(self):
        self.step.genStep("before begin to delete the tunnel group if it has")
        self.report.deltunnel()
        self.add_tunnel()
        
        self.step.genStep("select hub&spoke, click add and then choose one app")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_hub'],section=self.report.el['section topology'],num =2).click(1)
        self.report.be.link(ui_name=self.report.el['link def_add'],section=self.report.el['section hub_add']).click(2)
        
        assert_true(self.report.be.text(ui_name=self.report.el['text set_app_as_hub'],section=self.report.el['section add_profile']).is_displayed())
        row = len(self.report.tb.data())
        app_ch = random.choice(list(range(row))) + 1
        self.report.tb.set(row=app_ch,value = {self.report.el['table hub']:True})
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon edit_check'],ignore_hidden=True).xpath).click(1)
        hub_info = self.report.be.icon(attr=self.report.el['icon input_hub']).text
        app_add_name = hub_info.split('\n')
        self.step.genInfo("checkbox data: %s" %app_add_name)
        for namedata in app_add_name:
            self.report.be.checkbox(ui_name=namedata,section=self.report.be.icon(attr=self.report.el['icon input_hub'],ignore_hidden=True).xpath).set(True)

        self.step.genStep("choose only connect labels and select one of the labels, choose cross connect interfaces")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'],section=self.report.el['section interface'],num = 2).click(1)
        ch_name = random.choice(self.drive_data['wan_labels'])
        self.report.be.checkbox(ui_name=ch_name,section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(1)
        
        self.step.genStep("compare with restapi and uielement")
        rest_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        rest_get = self.report.parseRest(rest_data)
        ui_get_data = self.report.uirest()
       
        self.step.genInfo("restapi data: %s, ui data is : %s" %(rest_get,ui_get_data))
        assert_equal(rest_get, ui_get_data)

        self.step.genStep("choose all of the interface,not choose cross connect interfaces,then save again")
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][0],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][1],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][2],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(False)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(1)
  
        self.step.genStep("compare with restapi and uielement")
        gms_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        rest_get_data = self.report.parseRest(gms_data)
        ui_all_wan = self.report.uirest()
       
        self.step.genInfo("restapi data: %s, ui data is : %s" %(rest_get_data,ui_all_wan))
        assert_equal(rest_get_data,ui_all_wan)
        
        self.step.genStep("choose Mesh,choose one of the interface,then click save")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_mesh']).click(1)
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_con_interface']).click(1)
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'],section=self.report.el['section interface'],num = 2).click(1)
        self.report.be.checkbox(ui_name=ch_name,section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(1)
       
        self.step.genStep("compare with restapi and uielement")
        mesh_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        mesh_get_data = self.report.parseRest(mesh_data)
        ui_mesh = self.report.uirest()  
        
        self.step.genInfo("restapi data: %s, ui data is : %s" %(mesh_get_data,ui_mesh))
        assert_equal(mesh_get_data,ui_mesh)
        
        self.step.genStep("choose Hush&Spoke,choose connect all available interfaces,choose cross connect interfaces,then click save")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_hub'],section=self.report.el['section topology'],num =2).click(1)
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_con_interface']).click(1)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(1)
        
        self.step.genStep("compare with restapi and uielement")
        hush_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        hush_get_data = self.report.parseRest(hush_data)
        ui_hush = self.report.uirest()  
        
        self.step.genInfo("restapi data: %s, ui data is : %s" %(hush_get_data,ui_hush))
        assert_equal(hush_get_data,ui_hush)
        
        self.step.genStep("choose Mesh,choose only connect these labels and all of the interfaces,then click save")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_mesh']).click(1)
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'],section=self.report.el['section interface'],num = 2).click(1)
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][0],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][1],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.checkbox(ui_name=self.drive_data['wan_labels'][2],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(True)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).set(False)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(1)
        
        self.step.genStep("compare with restapi and uielement")
        label_data = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        label_get_data = self.report.parseRest(label_data)
        ui_label = self.report.uirest()  
        
        self.step.genInfo("restapi data: %s, ui data is : %s" %(label_get_data,ui_label))
        assert_equal(label_get_data,ui_label)

    def tearDown(self):
        try:
            self.report.deltunnel()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

