import logging

from api.common.loaduielements import LoadUIElements

logger=logging.getLogger(__name__)

class AlarmPanel(object):
    """
    Load alarm panel from UI
    """
    def __init__(self):
        self.ui = LoadUIElements()
        self.ui.readUIData("Gms_ui_resources")
        self.root_xpath = self.ui.uidata["text_panel_alarm"][1]

    def statistic(self):
        """
        Get all counts of alarms
        return: a dict of alarms. {"Critical":1, "Major":2, "Minor":3, "Warning":4}
        """
        stat = {}
        xpath = self.root_xpath + "/div"
        item_num = 1
        items = self.ui.getLocatorsBy("xpath", xpath)
        for item in items:
            item_xpath = xpath + "[" + str(item_num) + "]"
            item_txt = self.ui.getLocatorBy("xpath", item_xpath).text
            row = item_txt.split()
            if len(row) == 2:
                stat[row[1]] = int(row[0])
            item_num = item_num + 1
        logger.info("alarm statistic: %s" % stat)
        return stat
