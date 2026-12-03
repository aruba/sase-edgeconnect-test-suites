from .report import TabReport
from api.common.appliancerestsession import RestURL
import logging,time
logger = logging.getLogger(__name__)

class IpslaTab(TabReport):
    """
    Load 'IP SLA' tab from UI
    """
    def __init__(self):
        super(IpslaTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_ip_sla']]
        self.el = self.be.el['gms_ipsla_tab']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.IPSLA_CONFIG_MANAGERS
    
    def parseRest(self, rest_data):
        results = []
        for mgr_id in list(rest_data.keys()):
            rule = []
            rule.append('Yes' if rest_data[mgr_id]['enable'] else 'No')
            rule.append('Interface%s, Interval=%s' % (list(rest_data[mgr_id]['operation'].values())[0]['port-name'], rest_data[mgr_id]['interval']))
            rule.append('Disable Subnet Sharing' if list(rest_data[mgr_id]['downAction'].values())[0]['type'] == "subnet-share" else None)
            rule.append('Subnet Action: Default' if rest_data[mgr_id]['upAction'] == "def-subnet" else None)
            rule.append(rest_data[mgr_id]['comment'])
            rule.append('Up')
            results.append(rule)
        return results
    
    def confIpsla(self, monitor=None, down_action=None, up_action=None, comment=None, toggle=True):
        """
        Configure settins on dialog "IP SLA Rule".
        toggle: bool
        monitor: dict
        down_action: dict
        up_action: dict
        comment: string
        """
        vel = self.be.el['vxoa_conf_ipsla']
        if toggle:
            logger.info("Toggle ON.")
            self.be.icon(attr=vel['icon toggle_on'], comment='ON').click()
        else:
            logger.info("Toggle OFF.")
            self.be.icon(attr=vel['icon toggle_off'], comment='OFF').click()
            
        if monitor:
            logger.info("Set Monitor with '%s'." % monitor[vel['select monitor']])
            self.be.select(ui_name=vel['select monitor'], section=vel['section add_ipsla']).set(monitor[vel['select monitor']])
            time.sleep(2)
            self.waitWaitingDialogInvisiable()
            sec = self.be.icon(attr=vel['icon monitor'], comment='Monitor').xpath
            for element, val in list(monitor.items()):
                logger.info("Set %s with '%s'." % (element, val))
                if element == vel['select interface']:
                    self.be.select(ui_name=element, section=sec).set(val)
                elif element == vel['textarea address']:
                    self.be.textarea(ui_name=element, section=sec).set(val)
                elif element == vel['select monitor']:
                    continue
                elif element == vel['inputbox interval']:
                    self.be.inputbox(ui_name=element).set(val)
                else:
                    self.be.inputbox(ui_name=element, section=sec).set(val)
        
        if down_action:
            logger.info("Set Down Action with '%s'." % down_action[vel['select down_act']])
            self.be.select(ui_name=vel['select down_act'], section=vel['section add_ipsla']).set(down_action[vel['select down_act']])
            time.sleep(2)
            self.waitWaitingDialogInvisiable()
            sec = self.be.icon(attr=vel['icon down_act'], comment='Down Action').xpath
            for element, val in list(down_action.items()):
                logger.info("Set %s with '%s'." % (element, val))
                if element in [vel['select interface'], vel['select tunnel']]:
                    self.be.select(ui_name=element, section=sec).set(val)
                elif element in [vel['inputbox priority'], vel['inputbox delta']]:
                    self.be.inputbox(ui_name=element, section=sec).set(val)
                elif element == vel['select down_act']:
                    continue
        
        if up_action:
            logger.info("Set Up Action with '%s'." % up_action[vel['select up_act']])
            self.be.select(ui_name=vel['select up_act'], section=vel['section add_ipsla']).set(up_action[vel['select up_act']])
            time.sleep(2)
            self.waitWaitingDialogInvisiable()
            sec = self.be.icon(attr=vel['icon up_act'], comment='Up Action').xpath
            for element, val in list(up_action.items()):
                logger.info("Set %s with '%s'." % (element, val))
                if element in [vel['select interface'], vel['select tunnel']]:
                    self.be.select(ui_name=element, section=sec).set(val)
                elif element in [vel['inputbox priority'], vel['inputbox delta']]:
                    self.be.inputbox(ui_name=element, section=sec).set(val)
                elif element == vel['select down_act']:
                    continue
        
        if comment:
            self.be.textarea(ui_name=vel['textarea comment'], section=vel['section add_ipsla']).set(comment)
