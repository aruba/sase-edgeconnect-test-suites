from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
from api.common.globals import GmsTestGlobals
import socket
import time,re
import logging
logger=logging.getLogger(__name__)

class CurrentFlows(ApplianceMgmt):
    def __init__(self):
        super(CurrentFlows, self).__init__(["Monitoring", "Flows"])
        self.el = self.be.el['vxoa_monitor_current_flows']
        self.orch_ip = GmsTestGlobals.getGMSHost()['mgmt_addr']
        self.sp_host = applianceGet(RestURL.SPPORTAL_CONFIG)['host']
        self.sp_ip = None
        if self.sp_host:
            self.sp_ip = socket.gethostbyname_ex(self.sp_host)[2][0]

    def verifyCurrFlowsCount(self, loops=10, interval=5, expected=0, exclude_orch=True, exclude_portal=True):
        """
        Check if current flows table is empty
        loops: times to check, default is 10
        interval: time interval, default is 5 seconds
        expected: expected flows count
        exclude_orch: count the flows to Orchestrator?
        exclude_portal: count the flows to Ecorg portal?
        """
        for i in range(loops):
            self.be.icon(attr=self.el['icon refresh_btn'], ignore_hidden=True).click(1)
            time.sleep(interval)
            cft = self.tb.data()
            if exclude_orch and self.orch_ip:
                cft = [x for x in cft if self.orch_ip not in x]
            if exclude_portal and self.sp_ip:
                cft = [x for x in cft if self.sp_ip not in x]
            if len(cft) == expected:
                return True
        return False

    def getAlertDiagInfo(self):
        """
        Get all items of Diagnose Flow Alert dialog.
        return: a dict, {'Flow Information': {IP1:...,...}, 'Possible Solutions': ...}
        """
        alert_detail = {}
        i = 0
        alert_dlg = self.ui.getLocator("currflow_diagnose_flow_alert")
        fieldsets = alert_dlg.find_elements_by_tag_name("fieldset")
        for fieldset in fieldsets:
            fieldset_name = fieldset.find_element_by_xpath(".//legend/b").text
            alert_detail[fieldset_name] = fieldset.find_element_by_xpath(".//table").text
            if i == 0:
                values = alert_detail[fieldset_name].split("\n")
                alert_detail[fieldset_name] = {}
                for value in values:
                    m = value.split()
                    if "/" in value:
                        alert_detail[fieldset_name][m[0]] = m[3]
                        alert_detail[fieldset_name][m[2]] = m[5]
                    else:
                        alert_detail[fieldset_name][m[0]] = m[1]
            i += 1
        logger.info("Flow Alert dialog info: %s" % alert_detail)
        return alert_detail

    def getFlowDetail(self, tab='General'):
        """
        Get all items of Flow Detail dialog.
        Return: flow_detail = {"fieldset1":{"item_name1" : "item_value1"}}
        """
        flow_detail = {}
        self.be.link(ui_name=tab).click(1)
        detail_dlg = self.ui.getLocator("currflow_detail_dlg")
        fieldsets = detail_dlg.find_elements_by_xpath("./div/div[@class='divFieldClass']")
        for fieldset in fieldsets:
            fieldset_name = fieldset.find_element_by_xpath("./span").text
            if not fieldset_name: continue
            flow_detail[fieldset_name] = {}
            fieldset_values = fieldset.find_elements_by_xpath("./div")
            for item in fieldset_values:
                item_name = item.find_element_by_xpath(".//span[@class='keySpanClass']").text
                item_value = item.find_element_by_xpath(".//span[@class='valueSpanClass']").text.replace('\n',' ')
                flow_detail[fieldset_name][item_name] = item_value
        logger.info("Flow Detail dialog info: %s" % flow_detail)
        return flow_detail
    
    def getFlowDetailRest(self, app, other_app='no'):
        """
        Get flow details via Rest URL.
        app: application name
        Return: a dict, flow details
        """
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if x[3]==app]
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        logger.info("Flow Detail Rest info: %s" % details)
        return details
    
    def getFlowCategoriesCount(self):
        raw_text = self.be.icon(attr=self.el['icon flow_count']).text
        raw_list = re.split(r'[ |]+', raw_text)
        count = {}
        while raw_list:
            count[raw_list.pop()] = raw_list.pop()
        count['All'] = count['Active']
        count['Stale Policy'] = count['Stale']
        return count

    def setCustomize(self, options):
        """
        :param options: dict of options name and value
        :return:
        """
        self.be.button(ui_name=self.el['button def_customize']).click(1)
        for op in list(options.keys()):
            self.be.checkbox(ui_name=op, section=self.el['section custom_table']).set(options[op])
        self.be.button(ui_name=self.el['button ok']).click(1)

    def data(self, columns=None, include=True, exclude_orch=True, exclude_portal=True):
        cft = self.tb.data(columns, include)
        if exclude_orch and self.orch_ip:
            cft = [x for x in cft if self.orch_ip not in x]
        if exclude_portal and self.sp_ip:
            cft = [x for x in cft if self.sp_ip not in x]
        return cft
