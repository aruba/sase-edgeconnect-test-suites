import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.deployment,
    pytest.mark.test_deployment_validation
]
class TestDeploymentValidation(unittest.TestCase):
    """
    sel-162: Validations for NextHop, VLAN, Appliance IP, Mask and Max Bandwidth
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_DeploymentValidation(self):
        dep = ConfDeployment()
        msg_bar = dep.be.icon(attr=dep.be.el['common_element']['icon global_msg'], comment='Global Message')
        sec = dep.be.icon(attr=dep.el['icon bridge_layout']).xpath
        apply_btn = dep.be.button(ui_name=dep.el['button def_apply'])
        self.step.genStep("Get original configuration from rest")
        orig_dict = applianceGet(RestURL.DEPLOYMENT)
        max_bandwidth = orig_dict['scalars']['maxWanBandwidth']
        orig_config = dep.parseBridgeRest(orig_dict)
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip1 = "%s.10/24" % prefix1
        ip2 = "%s.20/24" % prefix1
        vlan1 = str(random.randint(1,4094))
        nh1 = "%s.10" % prefix1
        nh2 = "%s.1" % prefix1
        dep.configIfShaper([max_bandwidth])
        
        self.step.genStep("Input some invalid values to IP Address")
        for neg in negValue("number", [0,255], True):
            self.step.genInfo("Negative value: %s" % neg)
            dep.configBridgeInterfaces([[[None,None,neg,None,None,None,None,None,None]]])
            apply_btn.click(1)
            assert_true(msg_bar.is_displayed())
            dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        dep.configBridgeInterfaces([[[None,None,orig_config[0][0][2],None,None,None,None,None,None]]])
        
        self.step.genStep("Input some invalid values to VLAN")
        for neg in negValue("number", [1,4094], True):
            self.step.genInfo("Negative value: %s" % neg)
            dep.configBridgeInterfaces([[[None,None,None,neg,None,None,None,None,None]]])
            apply_btn.click(1)
            msg = dep.el['text invalid_vlan_range_msg']
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, msg)
            dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        dep.configBridgeInterfaces([[[None,None,None,orig_config[0][0][3],None,None,None,None,None]]])
        
        self.step.genStep("Input some invalid values to WAN Next Hop")
        for neg in negValue("number", [0,255], True):
            self.step.genInfo("Negative value: %s" % neg)
            dep.configBridgeInterfaces([[[None,None,None,None,None,None,None,None,neg]]])
            apply_btn.click(1)
            assert_true(msg_bar.is_displayed())
            dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        dep.configBridgeInterfaces([[[None,None,None,None,None,None,None,None,orig_config[0][0][8]]]])
        
        self.step.genStep("Input some invalid values to Max Bandwidth")
        for neg in negValue("number", [1,max_bandwidth], True):
            self.step.genInfo("Negative value: %s" % neg)
            dep.be.inputbox(ui_name=dep.el['inputbox total_outbound'],ignore_hidden=True,section=sec).set(neg)
            if isinstance(neg, str):
                msg = dep.el['text invalid_bw_char_msg']
            else:
                apply_btn.click(1)
                dep.waitWaitingDialogInvisiable()
                msg = dep.el['text invalid_bw_range_msg'] % max_bandwidth if neg > 0 else dep.el['text invalid_bw_range_msg2']
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, msg)
            dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        dep.be.inputbox(ui_name=dep.el['inputbox total_outbound'],ignore_hidden=True,section=sec).set(max_bandwidth)
        
        self.step.genStep("Input the same IPs to two interfaces")
        dep.configBridgeInterfaces([[[None,None,ip1,None,None,None,None,None,nh2],[None,None,ip1,None,None,None,None,None,nh2]]])
        dep.configIfShaper([max_bandwidth/2,max_bandwidth/2])
        apply_btn.click(1)
        dep.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, dep.el['text invalid_dup_appip'] % nh1)
        dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        
        self.step.genStep("Input the same IPs to Interface and WAN Next-hop")
        dep.configBridgeInterfaces([[[None,None,ip1,None,None,None,None,None,nh1]]])
        apply_btn.click(1)
        dep.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, dep.el['text invalid_appip_wannh'] % nh1)
        dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        
        self.step.genStep("Input IP Address and WAN next-hop that are not in the same subnet")
        dep.configBridgeInterfaces([[[None,None,orig_config[0][0][2],None,None,None,None,None,nh1]]])
        apply_btn.click(1)
        dep.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, dep.el['text invalid_wan_nexthop'] % (orig_config[0][0][2], nh1))
        dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        
        self.step.genStep("Add a new vlan with the same subnet")
        dep.configBridgeInterfaces([[[None,None,ip1,'',None,None,None,None,nh2],[None,None,ip1,vlan1,None,None,None,None,nh2]]])
        dep.configIfShaper([max_bandwidth/2,max_bandwidth/2])
        apply_btn.click(1)
        dep.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, dep.el['text invalid_same_subnets'] % (nh1, nh1))
        dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        
        self.step.genStep("Input 2 IPs with the same vlans")
        dep.configBridgeInterfaces([[[None,None,orig_config[0][0][2],vlan1,None,None,None,None,orig_config[0][0][8]],[None,None,ip1,vlan1,None,None,None,None,nh2]]])
        dep.configIfShaper([max_bandwidth/2,max_bandwidth/2])
        apply_btn.click(1)
        dep.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, dep.el['text invalid_vlan_unique'] % vlan1)
        dep.be.icon(attr=dep.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath).click()
        
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
