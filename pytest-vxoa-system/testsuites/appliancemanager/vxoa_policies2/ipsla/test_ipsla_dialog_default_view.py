import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.ipsla,
    pytest.mark.test_ipsla_dialog_default_view
]
class TestIpslaDialogDefaultView(unittest.TestCase):
    """
    VXOA-28127: Verify the elements on dialog "IP SLA Rule" are correct.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfIpsla()
        self.monitor_options = self.drive_data['monitor']
        self.down_action_options = self.drive_data['down_action']
        self.up_action_options = self.drive_data['up_action']
    
    def test_ipsla_dialog_default_view(self):
        self.step.genStep('Click on button "Add".')
        self.page.be.button(ui_name=self.page.el['button def_add']).click(3)
        
        self.step.genStep('Verify dialog "IP SLA Rule" is displayed.')
        assert_true(self.page.be.icon(attr=self.page.el['icon ipsla_dlg']).is_displayed())
        
        self.step.genStep('Verify below default elements are displayed.')
        toggle = self.page.be.icon(attr=self.page.el['icon toggle'])
        toggle_on = self.page.be.icon(attr=self.page.el['icon toggle_on'])
        monitor = self.page.be.select(ui_name=self.page.el['select monitor'],section=self.page.el['section add_ipsla'])
        monitor_sec = self.page.be.icon(attr=self.page.el['icon monitor']).xpath
        interval = self.page.be.inputbox(ui_name=self.page.el['inputbox interval'])
        down_action = self.page.be.select(ui_name=self.page.el['select down_act'],section=self.page.el['section add_ipsla'])
        down_action_sec = self.page.be.icon(attr=self.page.el['icon down_act']).xpath
        up_action = self.page.be.select(ui_name=self.page.el['select up_act'],section=self.page.el['section add_ipsla'])
        up_action_sec = self.page.be.icon(attr=self.page.el['icon up_act']).xpath
        comment = self.page.be.textarea(ui_name=self.page.el['textarea comment'])
        add = self.page.be.button(ui_name=self.page.el['button def_add'], section=self.page.el['section add_ipsla'])
        close = self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['section add_ipsla'])
        assert_true(toggle.is_displayed())
        assert_true('toggleOn' in toggle_on.attr_class)
        assert_true(monitor.is_displayed())
        assert_true(interval.is_displayed())
        assert_true(down_action.is_displayed())
        assert_true(up_action.is_displayed())
        assert_true(comment.is_displayed())
        assert_true(add.is_displayed())
        assert_true(add.is_enabled())
        assert_true(close.is_displayed())
        assert_true(close.is_enabled())
        
        # Monitor
        self.step.genStep('Verify options for "Monitor" are correct.')
        assert_equal(sorted(monitor.options), sorted(self.monitor_options))
        
        self.step.genStep('Select "Interface" as "Monitor".')
        self.page.confIpsla(monitor={self.page.el['select monitor']:self.monitor_options[0]})
        
        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=monitor_sec)
        assert_true(interface.is_displayed())
        
        self.step.genStep('Select "Ping" as "Monitor".')
        self.page.confIpsla(monitor={self.page.el['select monitor']:self.monitor_options[1]})
        
        self.step.genStep('Verify below elements are displayed.')
        address = self.page.be.textarea(ui_name=self.page.el['textarea address'],section=monitor_sec)
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=monitor_sec)
        keep_alive_interval = self.page.be.inputbox(ui_name=self.page.el['inputbox keep_alive'],section=monitor_sec)
        up_threshold = self.page.be.inputbox(ui_name=self.page.el['inputbox up_threshold'],section=monitor_sec)
        down_threshold = self.page.be.inputbox(ui_name=self.page.el['inputbox down_threshold'],section=monitor_sec)
        assert_true(address.is_displayed())
        assert_true(interface.is_displayed())
        assert_true(keep_alive_interval.is_displayed())
        assert_true(up_threshold.is_displayed())
        assert_true(down_threshold.is_displayed())
        
        self.step.genStep('Select "VRRP Monitor" as "Monitor".')
        self.page.confIpsla(monitor={self.page.el['select monitor']:self.monitor_options[2]})
        
        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=monitor_sec)
        assert_true(interface.is_displayed())

        self.step.genStep('Select "HTTP/HTTPS" as "Monitor".')
        self.page.confIpsla(monitor={self.page.el['select monitor']: self.monitor_options[3]})

        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'], section=monitor_sec)
        urls = self.page.be.select(ui_name=self.page.el['textarea urls'], section=monitor_sec)
        proxy_address = self.page.be.inputbox(ui_name=self.page.el['inputbox proxy_address'], section=monitor_sec)
        proxy_port = self.page.be.inputbox(ui_name=self.page.el['inputbox proxy_port'], section=monitor_sec)
        user_agent = self.page.be.textarea(ui_name=self.page.el['textarea user_agent'], section=monitor_sec)
        http_req_timeout = self.page.be.inputbox(ui_name=self.page.el['inputbox http_req_timeout'], section=monitor_sec)
        keep_alive_inter = self.page.be.inputbox(ui_name=self.page.el['inputbox keep_alive_inter'], section=monitor_sec)
        mark_up_success = self.page.be.inputbox(ui_name=self.page.el['inputbox mark_up_success'], section=monitor_sec)
        mark_down_fail = self.page.be.inputbox(ui_name=self.page.el['inputbox mark_down_fail'], section=monitor_sec)

        assert_true(interface.is_displayed())
        assert_true(urls.is_displayed())
        assert_true(proxy_address.is_displayed())
        assert_true(proxy_port.is_displayed())
        assert_true(user_agent.is_displayed())
        assert_true(http_req_timeout.is_displayed())
        assert_true(keep_alive_inter.is_displayed())
        assert_true(mark_up_success.is_displayed())
        assert_true(mark_down_fail.is_displayed())
        
        # Down Action
        self.step.genStep('Verify options for "Down Action" are correct.')
        assert_equal(sorted(down_action.options), sorted(self.down_action_options))
        
        self.step.genStep('Select "Enable Tunnel" as "Down Action".')
        self.page.confIpsla(down_action={self.page.el['select down_act']:self.down_action_options[0]})
        
        self.step.genStep('Verify below elements are displayed.')
        tunnel = self.page.be.select(ui_name=self.page.el['select tunnel'],section=down_action_sec)
        assert_true(tunnel.is_displayed())
        
        self.step.genStep('Select "Disable Tunnel" as "Down Action".')
        self.page.confIpsla(down_action={self.page.el['select down_act']:self.down_action_options[1]})
        
        self.step.genStep('Verify below elements are displayed.')
        tunnel = self.page.be.select(ui_name=self.page.el['select tunnel'],section=down_action_sec)
        assert_true(tunnel.is_displayed())
        
        self.step.genStep('Select "Advertise Subnets" as "Down Action".')
        self.page.confIpsla(down_action={self.page.el['select down_act']:self.down_action_options[2]})
        
        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=down_action_sec)
        assert_true(interface.is_displayed())
        
        self.step.genStep('Select "Decrease VRRP Priority" as "Down Action".')
        self.page.confIpsla(down_action={self.page.el['select down_act']:self.down_action_options[3]})
        
        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=down_action_sec)
        priority = self.page.be.inputbox(ui_name=self.page.el['inputbox priority'],section=down_action_sec)
        assert_true(interface.is_displayed())
        assert_true(priority.is_displayed())
        
        self.step.genStep('Select "Disable Subnet Sharing" as "Down Action".')
        self.page.confIpsla(down_action={self.page.el['select down_act']:self.down_action_options[4]})
        
        self.step.genStep('Verify no elements are displayed.')
        assert_false(self.page.be.icon(attr=self.page.el['icon down_act']).text)
        
        self.step.genStep('Select "Increase VRRP Priority" as "Down Action".')
        self.page.confIpsla(down_action={self.page.el['select down_act']:self.down_action_options[5]})
        
        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=down_action_sec)
        priority = self.page.be.inputbox(ui_name=self.page.el['inputbox priority'],section=down_action_sec)
        assert_true(interface.is_displayed())
        assert_true(priority.is_displayed())
        
        self.step.genStep('Select "Modify Subnet Metric" as "Down Action".')
        self.page.confIpsla(down_action={self.page.el['select down_act']:self.down_action_options[6]})
        
        self.step.genStep('Verify below elements are displayed.')
        delta = self.page.be.inputbox(ui_name=self.page.el['inputbox delta'],section=down_action_sec)
        assert_true(delta.is_displayed())
        
        self.step.genStep('Select "Remove Auto Subnets" as "Down Action".')
        self.page.confIpsla(down_action={self.page.el['select down_act']:self.down_action_options[7]})
        
        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=down_action_sec)
        assert_true(interface.is_displayed())
        
        # Up Action
        self.step.genStep('Verify options for "Up Action" are correct.')
        assert_equal(sorted(up_action.options), sorted(self.up_action_options))
        
        self.step.genStep('Select "Enable Tunnel" as "Up Action".')
        self.page.confIpsla(up_action={self.page.el['select up_act']:self.up_action_options[0]})
        
        self.step.genStep('Verify below elements are displayed.')
        tunnel = self.page.be.select(ui_name=self.page.el['select tunnel'],section=up_action_sec)
        assert_true(tunnel.is_displayed())
        
        self.step.genStep('Select "Disalbe Tunnel" as "Up Action".')
        self.page.confIpsla(up_action={self.page.el['select up_act']:self.up_action_options[1]})
        
        self.step.genStep('Verify below elements are displayed.')
        tunnel = self.page.be.select(ui_name=self.page.el['select tunnel'],section=up_action_sec)
        assert_true(tunnel.is_displayed())
        
        self.step.genStep('Select "Decrease VRRP Priority" as "Up Action".')
        self.page.confIpsla(up_action={self.page.el['select up_act']:self.up_action_options[2]})
        
        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=up_action_sec)
        priority = self.page.be.inputbox(ui_name=self.page.el['inputbox priority'],section=up_action_sec)
        assert_true(interface.is_displayed())
        assert_true(priority.is_displayed())
        
        self.step.genStep('Select "Increase VRRP Priority" as "Up Action".')
        self.page.confIpsla(up_action={self.page.el['select up_act']:self.up_action_options[3]})
        
        self.step.genStep('Verify below elements are displayed.')
        interface = self.page.be.select(ui_name=self.page.el['select interface'],section=up_action_sec)
        priority = self.page.be.inputbox(ui_name=self.page.el['inputbox priority'],section=up_action_sec)
        assert_true(interface.is_displayed())
        assert_true(priority.is_displayed())
        
        self.step.genStep('Select "Default Subnet Action" as "Up Action".')
        self.page.confIpsla(up_action={self.page.el['select up_act']:self.up_action_options[4]})
        
        self.step.genStep('Verify no elements are displayed.')
        assert_false(self.page.be.icon(attr=self.page.el['icon up_act']).text)
        
        self.step.genStep('Select "VRRP Default" as "Up Action".')
        self.page.confIpsla(up_action={self.page.el['select up_act']:self.up_action_options[5]})
        
        self.step.genStep('Verify no elements are displayed.')
        assert_false(self.page.be.icon(attr=self.page.el['icon up_act']).text)
        
        self.step.genStep('Close the dialog.')
        close.click()
        
        self.step.genStep('Verify dialog is closed.')
        assert_false(self.page.be.icon(attr=self.page.el['icon ipsla_dlg']).is_existed())
        
        self.step.genStep('Reopen the dialog.')
        self.page.be.button(ui_name=self.page.el['button def_add']).click(3)
        
        self.step.genStep('Click on "X".')
        self.page.be.icon(attr=self.page.be.el['common_element']['icon dlg_titlebar_close'],section=self.page.el['section add_ipsla']).click()
        
        self.step.genStep('Verify dialog is closed.')
        assert_false(self.page.be.icon(attr=self.page.el['icon ipsla_dlg']).is_existed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
