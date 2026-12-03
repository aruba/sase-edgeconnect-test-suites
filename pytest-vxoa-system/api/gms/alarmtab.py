from .report import TabReport
import time
import logging
import datetime
logger=logging.getLogger(__name__)

class AlarmTab(TabReport):
    """
    Load alarm tab from UI
    """
    def __init__(self):
        super(AlarmTab, self).__init__()
        self.el = self.be.el['gms_alarms']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_alarms']]
        
    def parseGMSalarmsActiveRest(self, rest,clearable):
        """
        Get the alarms_active rest data, make a list as below:
        [[Orchestrator,20-Jul-16 10:54,major,source,description,action,ack],[]]
        ''' clearable: None, return all
                   True, return clearable alarms
                   False, return unclearable alarms
        """
        results = []
        if clearable == None:
            entries = [x for x in rest if x['closed']==False]
        else:
            entries = [x for x in rest if x['closed']==False and x['clearable']==True]
        for entry in entries:
            alarm_time =  time.strftime('%d-%b-%y %H:%M', time.localtime(entry['timeOccurredInMills']/1000))
            severity = entry['severity'].capitalize()
            source = ''
            alarm_description = entry['description']
            recommended_action = ''
            ack = entry['acknowledged']
            results.append(['Orchestrator',alarm_time, severity, source, alarm_description, recommended_action, ack])
        logger.info("alarms active table data: %s" % results)
        return results

    def parseGMSalarmsHistoryRest(self, rest, gms_or_appliance):
        """
        Get the alarms_history rest data, make a list as below:
        [[Orchestrator,20-Jul-16 10:54,major,source,description,action,ack],[]]
        ''' gms_or_appliance: gms, appliance
                   gms, return gms alarms
                   appliance, return appliance alarms
        """
        results = []
        for entry in rest:
            if entry['closed'] == True:
                alarm_time =  time.strftime('%d-%b-%y %H:%M', time.localtime(entry['timeOccurredInMills']/1000))
                cleared_time =  time.strftime('%d-%b-%y %H:%M', time.localtime(entry['clearedTimeInMills']/1000))
                severity = entry['severity'].capitalize()
                
                if 'source' in list(entry.keys()):
                    source = entry['source']
                else:
                    source = ''
                    
                alarm_description = entry['description']
                
                if 'recommendedAction' in list(entry.keys()):
                    recommended_action = entry['recommendedAction']
                else:
                    recommended_action = ''
                    
                ack = entry['acknowledged']
                if gms_or_appliance == 'Orchestrator':
                    results.append(['Orchestrator',alarm_time, cleared_time, severity, source, alarm_description, recommended_action, ack])
                else:
                    results.append([entry['hostName'],alarm_time, cleared_time, severity, source, alarm_description, recommended_action, ack])
            else:
                logger.info("entry['closed'] === : %s" % entry['closed'])
        logger.info("alarms active table data: %s" % results)
        return results
        
    def parseGMSalarmsAllRest(self, rest, gms_or_appliance):
        """
        Get the alarms_all rest data, make a list as below:
        [[Orchestrator,20-Jul-16 10:54,major,source,description,action,ack],[]]
        ''' gms_or_appliance: gms, appliance
                   gms, return gms alarms
                   appliance, return appliance alarms
        """
        results = []
        for entry in rest:
            alarm_time =  time.strftime('%d-%b-%y %H:%M', time.localtime(entry['timeOccurredInMills']/1000))
            logger.info("entry['clearedTimeInMills'] === : %s" % entry['clearedTimeInMills'])
            if entry['clearedTimeInMills'] == 0:
                cleared_time = ""
            else:
                cleared_time = time.strftime('%d-%b-%y %H:%M', time.localtime(entry['clearedTimeInMills']/1000))
            severity = entry['severity'].capitalize()
            if 'source' in list(entry.keys()):
                source = entry['source']
            else:
                source = ''
                    
            alarm_description = entry['description']
            
            if 'recommendedAction' in list(entry.keys()):
                recommended_action = entry['recommendedAction']
            else:
                recommended_action = ''
                    
            ack = entry['acknowledged']
            if gms_or_appliance == 'Orchestrator':
                results.append(['Orchestrator',alarm_time, cleared_time, severity, source, alarm_description, recommended_action, ack])
            else:
                results.append([entry['hostName'],alarm_time, cleared_time, severity, source, alarm_description, recommended_action, ack])
        logger.info("alarms active table data: %s" % results)
        return results


    def parseApplianceAlarmsActiveRest(self, rest, app_name,clearable,all_or_active):
        """
        Get the appliance rest data, make a list as below:
        [[appliance,20-Jul-16 10:54,major,source,description,action,ack],[]]
         ''' clearable: None, return all
                   True, return clearable alarms
                   False, return unclearable alarms
            all_or_active: all, active
                    all:[[appliance,20-Jul-16 10:54,,'',major,source,description,action,ack],[]]
                    active:[[appliance,20-Jul-16 10:54,major,source,description,action,ack],[]]
        """
        results = []
        if clearable == None:
            entries = rest["outstanding"]
        else:
            entries = [x for x in rest["outstanding"] if x['clearable']==True]
        for entry in entries:
            alarm_time =  time.strftime('%d-%b-%y %H:%M', time.localtime(int(entry['time'])/1000))
            if entry['severity'] == 1:
                severity = 'Warning'
            elif entry['severity'] == 2:
                severity = 'Minor'
            elif entry['severity'] == 3:
                severity = 'Major'
            elif entry['severity'] == 4:
                severity = 'Critical'
            source = entry['source']
            alarm_description = entry['description']
            recommended_action = entry['recommendation']
            ack = entry['acknowledged']
            if all_or_active == 'active':
                results.append([app_name,alarm_time, severity, source, alarm_description, recommended_action, ack])
            else:
                results.append([app_name,alarm_time, "", severity, source, alarm_description, recommended_action, ack])
        logger.info("alarms active table data: %s" % results)
        return results

    def __alarmSummary(self, alarm_from):
        """
        Return a dict of alarm summary
        Example: {'Critical':1, 'Major':2, 'Minor':3, 'Warning':4}
        """
        summary = {}
        lis = self.ui.getLocators(alarm_from)
        for li in lis:
            li_txt = li.text
            row = li_txt.split()
            if len(row) == 2:
                summary[row[1]] = int(row[0])
        logger.info("alarm %s data: %s" % (alarm_from, summary))
        return summary

    def applianceAlarmSummary(self):
        """
        Get the summary of appliance alarm
        Return: list of records.
        """
        return self.__alarmSummary("element_appalarm_sum")

    def gmsAlarmSummary(self):
        """
        Get the summary of gms alarm
        Return: list of records.
        """
        return self.__alarmSummary("element_gmsalarm_sum")
    

