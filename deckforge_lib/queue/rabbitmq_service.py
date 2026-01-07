import json
import logging
import signal
import sys
from typing import Callable, Optional

import pika
from pika.adapters.blocking_connection import BlockingChannel

logger = logging.getLogger("deckforge_common.rabbitmq")

class RabbitMQService:
    """
    Shared RabbitMQ service with connection management and lifecycle handling.
    """

    def __init__(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
        virtual_host: str = "/",
        heartbeat: int = 600,
        blocked_connection_timeout: int = 300,
        service_name: str = "Common"
    ):
        self._host = host
        self._port = port
        self._username = username
        self._password = password
        self._virtual_host = virtual_host
        self._heartbeat = heartbeat
        self._timeout = blocked_connection_timeout
        self._service_name = service_name

        self._closing = False
        self._connection = None
        self._channel: Optional[BlockingChannel] = None

        self._setup_signal_handlers()
        self._connect()

    def _connect(self) -> None:
        credentials = pika.PlainCredentials(self._username, self._password)
        params = pika.ConnectionParameters(
            host=self._host,
            port=self._port,
            virtual_host=self._virtual_host,
            credentials=credentials,
            heartbeat=self._heartbeat,
            blocked_connection_timeout=self._timeout,
        )

        self._connection = pika.BlockingConnection(params)
        self._channel = self._connection.channel()
        self._channel.basic_qos(prefetch_count=1)

        logger.info(f"{self._service_name} RabbitMQ connection established")

    def publish(self, queue_name: str, message: dict) -> None:
        if not self._channel or not self._channel.is_open:
            self._connect()

        self._channel.queue_declare(queue=queue_name, durable=True)
        self._channel.basic_publish(
            exchange="",
            routing_key=queue_name,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,  # persistent
            ),
        )
        logger.info(f"Published message to {queue_name}: {message}")

    def consume(self, queue_name: str, callback: Callable) -> None:
        if not self._channel or not self._channel.is_open:
            self._connect()
            
        self._channel.queue_declare(queue=queue_name, durable=True)

        def _on_message(ch, method, properties, body):
            if self._closing:
                ch.basic_nack(method.delivery_tag, requeue=True)
                return

            try:
                message = json.loads(body)
            except json.JSONDecodeError:
                logger.error("Invalid JSON message received, rejecting")
                ch.basic_nack(method.delivery_tag, requeue=False)
                return

            callback(message, method.delivery_tag)

        self._channel.basic_consume(
            queue=queue_name,
            on_message_callback=_on_message,
            auto_ack=False,
        )

        logger.info(f"Started consuming queue: {queue_name}")

        try:
            self._channel.start_consuming()
        except KeyboardInterrupt:
            self.close()

    def ack(self, delivery_tag: int) -> None:
        if self._channel and self._channel.is_open:
            self._channel.basic_ack(delivery_tag)

    def nack(self, delivery_tag: int, requeue: bool = False) -> None:
        if self._channel and self._channel.is_open:
            self._channel.basic_nack(delivery_tag, requeue=requeue)

    def _setup_signal_handlers(self) -> None:
        signal.signal(signal.SIGINT, self._shutdown)
        signal.signal(signal.SIGTERM, self._shutdown)

    def _shutdown(self, sig, frame):
        logger.info("Shutdown signal received, stopping consumer...")
        self._closing = True

        if self._channel and self._channel.is_open:
            self._channel.stop_consuming()

        self.close()
        sys.exit(0)

    def close(self) -> None:
        if self._channel and self._channel.is_open:
            self._channel.close()

        if self._connection and self._connection.is_open:
            self._connection.close()

        logger.info(f"{self._service_name} RabbitMQ connection closed")
