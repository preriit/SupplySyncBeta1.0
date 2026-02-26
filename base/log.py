import os
import logging
import datetime

from base.middleware.request import get_task_id, get_request_id


class JsonFilter(logging.Filter):
    def filter(self, record):
        if not isinstance(record.msg, dict):
            record.msg = {
                'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'),
                'message': record.msg,
                'context': record.args,
                'level': record.levelname,
                'task_id': get_task_id(),
                'request_id': get_request_id(),
                'caller': os.path.relpath(record.pathname) + ':' + record.funcName + ':' + str(record.lineno),
            }
        return True
