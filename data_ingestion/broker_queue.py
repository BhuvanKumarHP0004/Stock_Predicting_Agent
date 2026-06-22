class KafkaMessageQueueMock:
    def __init__(self):
        self.queue = []
        
    def publish(self, topic: str, message: dict):
        print(f"[Broker/Kafka] Publishing to {topic}: {message.get('ticker', 'UNKNOWN')}")
        self.queue.append((topic, message))
        
    def consume(self, topic: str):
        # Return all messages for topic, clearing them
        messages = [msg for t, msg in self.queue if t == topic]
        self.queue = [(t, msg) for t, msg in self.queue if t != topic]
        return messages

# Global singleton for mocking
message_queue = KafkaMessageQueueMock()
