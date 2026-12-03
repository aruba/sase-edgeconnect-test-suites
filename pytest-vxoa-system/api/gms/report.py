import logging
import time
from api.common.loaduielements import LoadUIElements
from api.common.basicelement import BasicElement
from api.common.table import Table
logger=logging.getLogger(__name__)

class TabReport(object):
    """
    Load the report table from UI
    """
    def __init__(self):
        self.ui = LoadUIElements()
        self.ui.readUIData("Gms_ui_resources")
        self.be = BasicElement()
        self.tb = Table()
        
    def getReportData(self, table_from, html_cols=[], input_cols=[]):
        """
        table_from: the locator of table to fetch data
        html_cols: list of columns to fetch html source
        input_cols: list of input columns
        Return: set of records. Each record is a list
        """
        report = []
        html_cols = [int(x) for x in html_cols]
        input_cols = [int(x) for x in input_cols]
        tbody = self.ui.getLocator(table_from)
        table_tr0_td0 = tbody.find_element_by_xpath(".//tr/td")
        if table_tr0_td0.get_attribute("class") == "dataTables_empty":
            logger.info("table is empty: %s" % table_tr0_td0.text)
            return report
        trs = tbody.find_elements_by_tag_name("tr")
        for tr in trs:
            tds = tr.find_elements_by_tag_name("td")
            row = []
            for td_num, td in enumerate(tds):
                if td_num in html_cols:
                    row.append(td.get_attribute("innerHTML"))
                elif td_num in input_cols:
                    row.append(td.find_element_by_tag_name("input").get_attribute("value"))
                else:
                    row.append(td.text)
            report.append(row)
        logger.info("table %s data: %s" % (table_from, report))
        return report
        
    def parseReportInfo(self, report_info_lable):
        """
        Get the sequences of the first and last records in current report, alse get the total numbers of records  in all reports.
        Return: A list like this:l1 = ['1', '25', '174'], l1[0] is the sequence of the first record, l1[1] is the last record, l1[2] is the total number.
        """
        report_info = self.ui.getLocator(report_info_lable)
        info_str = report_info.text
        logging.info("The summary of records displayed in web page is: %s" % info_str)
        info_list = info_str.split(' ')
        info_list = [info_list[1], info_list[3], info_list[5]]
        for i in range(3):
            info_list[i] = info_list[i].replace(',', '')
        return info_list
    
    def checkElementsDisplayed(self, elements):
        """
        Check if all the web elements are displayed
        Return: True/False
        """
        result = True
        for element in elements:
            #if not self.ui.checkLocatorPresent(element):
            if self.ui.checkLocatorPresent(element) and self.ui.getLocator(element).is_displayed():
                logger.info("web element %s is displayed" % element)
            else:
                result = False
                logger.info("web element %s is NOT displayed" % element)
                break
        return result
    
    def getElementText(self, element_loc):
        """
        Get span text of web element.
        return: The string of the text.
        """
        loc = self.ui.getLocator(element_loc)
        return loc.text
        
    def button(self, button_name, operation="is_displayed", section=None, interval=1):
        """
        Locate the specified button in WEB UI. 
        button_name: The display name of button in the WEB UI.
        operation: Accept "is_displayed", "is_enabled","click" method.
        section: A locator which is used to narrow down the scope when the current page include more than one button with the same name. 
        Return: The status of the specified button.
        """
        type_group = ["//input[@type='button'][@value='%s']" % button_name,
                    "//input[@type='submit'][@value='%s']" % button_name,
                    "//button[span/text()='%s']" % button_name,
                    "//button[text()='%s']" % button_name,
                    "//label[@role='button'][span/text()='%s']" % button_name]
        button_xpath = '|'.join(type_group)
        if section:
            locs = section.find_elements_by_xpath(button_xpath.replace('//','.//'))
        else:
            locs = self.ui.getLocatorsBy("xpath", button_xpath)
        for loc in locs:
            if loc.is_displayed():
                val = eval("loc.%s()" % operation)
                if val != None:
                    return val
                else:
                    time.sleep(interval)

    def waitWaitingDialogInvisiable(self, timeout = 20):
        self.be.wait(timeout).until(self.be.ec.invisibility_of_element_located(self.be.icon(attr=self.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        time.sleep(1)

    def waitProgressBarInvisiable(self, timeout=20):
        self.be.wait(timeout).until(self.be.ec.invisibility_of_element_located(self.be.icon(attr=self.be.el['common_element']['icon progressbar'],comment='Progress Bar').xpath))
        time.sleep(1)
        
    def waitProgressBarVisiable(self, timeout=20):
        self.be.wait(timeout).until(self.be.ec.visibility_of_element_located(self.be.icon(attr=self.be.el['common_element']['icon progressbar'],comment='Progress Bar').xpath))
        time.sleep(1)
        
    def waitBtnClickable(self, btn, timeout=40):
        self.be.wait(timeout).until(self.be.ec.element_to_be_clickable(btn.xpath))
        time.sleep(1)

    def parseNeConfig(self, ne_config):
        """
        ne_configs: [[name1, rest1],[name2, rest2]]
        Return: [[name1,value11],[name1,value12],[name2,value21],[name2,value22]]
        """
        results = []
        for config in ne_config:
            results.extend([config[0:1]+x for x in self.parseRest(config[1])])
        return results

    def parseMatchCriteria(self, rule):
        match = []
        criteria = [['acl','ACL',['']],
                    ['either_dns','Domain',['']],
                    ['src_dns','Source Domain',['']],
                    ['dst_dns','Dest Domain',['']],
                    ['either_service','IP Intelligence',['']],
                    ['src_service','Source IP Intelligence',['']],
                    ['dst_service','Dest IP Intelligence',['']],
                    ['either_geo','Location',['']],
                    ['src_geo','Source Location',['']],
                    ['dst_geo','Dest Location',['']],
                    ['application','Application',['','any']],
                    ['app_group', 'Application group',['','any']],
                    ['protocol','Protocol',['']],
                    ['dscp','DSCP',['','any']],
                    ['vlan','Interface',['','any']],
                    ['src_ip','Source IP/Subnet',['','any','0.0.0.0/0','::/0']],
                    ['dst_ip','Dest IP/Subnet',['','any','0.0.0.0/0','::/0']],
                    ['either_port','Port',['','0']],
                    ['src_port','Source Port',['','0']],
                    ['dst_port','Destination Port',['','0']]]
        for crt in criteria:
            if crt[0] in rule and rule[crt[0]] not in crt[2]:
                match.append("%s %s" % (crt[1], rule[crt[0]]))
        if not match:
            desc = 'Match Everything'
        else:
            desc = ',  '.join(match)
        return desc
