import pytest
from api.common.gms_apmgm_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.TestTunnelstabCheckTableData
]
class TestTunnelstabCheckTableData(unittest.TestCase):
    """
    Verify the tunnels data is shown correctly for each appliance.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.tolerance = int(self.drive_data['up_time_tolerance'][0])
       
    #def convertSeconds(self, time_string):
        #"""
        #Change time string '1d 1h 2m 12s' to a number of seconds.
        #"""
        #if time_string == '0':
            #up_time = 0
        #else:
            #tl1 = time_string.split(' ')
            #rec = re.compile('(\d+)(.*)')
            #dict1 = {'d':60*60*24, 'h':60*60, 'm':60, 's':1}
            #up_time = 0
            #for item in tl1:
                #mth = rec.match(item)
                #up_time += int(mth.group(1)) * dict1[mth.group(2)]
        #return up_time
            
    def test_tunnelstabCheckTableData(self):
        self.step.genStep('Select option "Tunnels" from Tabs.')
        ttg = TunnelsTabGms()
        menugms = MenuGms()
        time.sleep(10)
        menugms.open(ttg.menu_nav[0], ttg.menu_nav[1])
        self.gms_window = Sel().getCurrentWindow()
        
        self.step.genStep('Open another window and log into the tunnels page of the appliance I.')
        self.app1_window = Sel().openNewWindow()
        Sel().switchWindow(self.app1_window)
        app1 = ApMgmGlobals.getAppliance()
        app1_node_name = app1['mgmt_addr'] + ' ' + '(' + app1['name'].upper() + ')'
        app2 = ApMgmGlobals.getOtherAppliance()
        app2_node_name = app2['mgmt_addr'] + ' ' + '(' + app2['name'].upper() + ')'
        assert_true(LoginAp(app1).login())
        tunnelap1 = ConfTunnelsAp()
        
        self.step.genStep("Get Tunnel's infomation.")
        info_list_app1 = tunnelap1.tb.data(columns=['', tunnelap1.el['table auto_discover_mtu'], tunnelap1.el['table auto_max_bw'], tunnelap1.el['table admin_state'], tunnelap1.el['table uptime'], tunnelap1.el['table mtu'], tunnelap1.el['table advanced_tunnel'], tunnelap1.el['table alert_tunnel']], included=False)[0]
        
        self.step.genStep('Switch to GMS and only select appliance I in menu tree.')
        Sel().switchWindow(self.gms_window)
        gms_tree = DynaTreeGms()
        gms_tree.select(app1_node_name)
        
        self.step.genStep('Get the tunnel infomation of appliance I and verify it is right.')
        time.sleep(10)
        #ttg.be.button(ui_name=ttg.be.el['common_element']['button sel_an_act']).click(0.5)
        ttg.be.icon(attr=ttg.be.el['common_element']['icon refresh_btn']).click(5)
        table_data_app1 = ttg.tb.data(columns=[ttg.el['table appliance_name'], ttg.el['table hdr_adv_opt'], ttg.el['table hdr_mtu']], included=False)[0]
        self.step.genInfo('Tunnel data: %s, Expected data: %s' % (table_data_app1, info_list_app1))
        assert_equal(info_list_app1.sort(),table_data_app1.sort())
        self.step.genInfo("Tunnel data showed in GMS is right.")
        gms_tree.disselect(app1_node_name)
        
        self.step.genStep('Open another window and log into the tunnels page of the appliance II.')
        self.app2_window = Sel().openNewWindow()
        Sel().switchWindow(self.app2_window)
        assert_true(LoginAp(app2).login())
        tunnelap2 = ConfTunnelsAp()
        
        self.step.genStep("Get Tunnel's infomation.")
        time.sleep(3)
        info_list_app2 = tunnelap2.tb.data(columns=['', tunnelap2.el['table auto_discover_mtu'], tunnelap2.el['table auto_max_bw'], tunnelap2.el['table admin_state'], tunnelap2.el['table uptime'], tunnelap2.el['table mtu'], tunnelap2.el['table advanced_tunnel'], tunnelap2.el['table alert_tunnel']], included=False)[0]
        
        self.step.genStep('Switch to GMS and only select appliance II in menu tree.')
        Sel().switchWindow(self.gms_window)
        gms_tree.select(app2_node_name)
        
        self.step.genStep('Get the tunnel infomation of appliance II and verify it is right.')
        time.sleep(2)
        ttg.be.icon(attr=ttg.be.el['common_element']['icon refresh_btn']).click(1)
        table_data_app2 = ttg.tb.data(columns=[ttg.el['table appliance_name'], ttg.el['table hdr_adv_opt'], ttg.el['table hdr_mtu']], included=False)[0]
        self.step.genInfo('Tunnel data: %s, Expected data: %s' % (table_data_app2, info_list_app2))
        assert_equal(info_list_app2.sort(),table_data_app2.sort())
        self.step.genInfo("Tunnel data showed in GMS is right.")

        self.step.genStep('Select the both two apps in menu tree and verify the data is right.')
        gms_tree.select(app1_node_name)
        table_data = ttg.tb.data(columns=[ttg.el['table tunnel_name'], ttg.el['table hdr_oper_status'],
                        ttg.el['table hdr_local_ip'], ttg.el['table hdr_remote_ip'], ttg.el['table hdr_max_bw'], ttg.el['table hdr_mode']], included=True)
        for rd in table_data:
            rd.sort()
            #if rd[2][-6:] == '(Auto)':
                #rd[2] = rd[2][:-6]
        self.step.genInfo('Tunnel data: %s, Expected data: %s' % (table_data, [info_list_app1, info_list_app2]))
        assert_true(assertRecordsEqual(table_data, [info_list_app1, info_list_app2]))
        self.step.genInfo("Tunnel data showed in GMS is right.")
        
        self.step.genStep('Disselect all appliances and verify prompting text for selecting appliance is displayed.')
        gms_tree.disselect(app1_node_name)
        gms_tree.disselect(app2_node_name)
        table_data_unsel = ttg.tb.data(columns=[ttg.el['table hdr_local_ip'], ttg.el['table hdr_remote_ip'],ttg.el['table hdr_max_bw'],
                ttg.el['table tunnel_name'], ttg.el['table hdr_mode'], ttg.el['table hdr_oper_status']], included=True)
        table_data_unsel[0].sort()
        table_data_unsel[1].sort()
        
        assert_true(assertRecordsEqual(table_data, table_data_unsel))
        
    def tearDown(self):
        try:
            LogoutGms().logout()
            Sel().switchWindow(self.app1_window)
            LogoutAp().logout()
            Sel().switchWindow(self.app2_window)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
