"""
Portfolio - Gestión de posiciones y capital con patrones de diseño

Esta clase demuestra:
1. Encapsulación: Protección de datos críticos del portfolio
2. Observer Pattern: Notificación de cambios en el portfolio
3. Strategy Pattern: Diferentes métodos de gestión de riesgo
4. Single Responsibility: Cada clase tiene una responsabilidad específica

Ejemplo de uso:
    portfolio = Portfolio(initial_capital=10000)
    portfolio.add_observer(risk_manager)
    portfolio.open_position("GBPNZD", "BUY", 1000, 1.8500)
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
from dataclasses import dataclass, field
from enum import Enum
import logging
from threading import Lock


class PositionType(Enum):
    """Tipos de posición"""
    LONG = "LONG"
    SHORT = "SHORT"


class PositionStatus(Enum):
    """Estados de una posición"""
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    PENDING = "PENDING"


@dataclass
class Position:
    """
    Clase que representa una posición de trading
    
    Demuestra el uso de dataclasses para estructuras de datos
    inmutables con validación automática.
    """
    symbol: str
    position_type: PositionType
    size: float
    entry_price: float
    entry_time: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    exit_price: Optional[float] = None
    exit_time: Optional[datetime] = None
    status: PositionStatus = PositionStatus.OPEN
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    commission: float = 0.0
    swap: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validaciones después de la inicialización"""
        if self.size <= 0:
            raise ValueError("El tamaño de la posición debe ser positivo")
        
        if self.entry_price <= 0:
            raise ValueError("El precio de entrada debe ser positivo")
        
        if self.stop_loss is not None and self.stop_loss <= 0:
            raise ValueError("El stop loss debe ser positivo")
    
    @property
    def is_open(self) -> bool:
        """Verificar si la posición está abierta"""
        return self.status == PositionStatus.OPEN
    
    @property
    def is_long(self) -> bool:
        """Verificar si es una posición larga"""
        return self.position_type == PositionType.LONG
    
    @property
    def is_short(self) -> bool:
        """Verificar si es una posición corta"""
        return self.position_type == PositionType.SHORT
    
    def calculate_pnl(self, current_price: float) -> float:
        """
        Calcular P&L actual de la posición
        
        Args:
            current_price: Precio actual del mercado
            
        Returns:
            P&L en unidades de la divisa base
        """
        if not self.is_open:
            # Si está cerrada, usar el precio de salida
            price_diff = (self.exit_price or current_price) - self.entry_price
        else:
            price_diff = current_price - self.entry_price
        
        # Invertir el signo para posiciones cortas
        if self.is_short:
            price_diff = -price_diff
        
        gross_pnl = price_diff * self.size
        net_pnl = gross_pnl - self.commission - self.swap
        
        return net_pnl
    
    def close_position(self, exit_price: float, exit_time: Optional[datetime] = None) -> float:
        """
        Cerrar la posición
        
        Args:
            exit_price: Precio de salida
            exit_time: Tiempo de salida (opcional)
            
        Returns:
            P&L final de la posición
        """
        if not self.is_open:
            raise ValueError("La posición ya está cerrada")
        
        self.exit_price = exit_price
        self.exit_time = exit_time or datetime.now(timezone.utc)
        self.status = PositionStatus.CLOSED
        
        return self.calculate_pnl(exit_price)


class PortfolioEvent:
    """
    Evento del portfolio para el patrón Observer
    """
    
    def __init__(self, event_type: str, data: Dict[str, Any]):
        self.event_type = event_type
        self.data = data
        self.timestamp = datetime.now(timezone.utc)


class PortfolioObserver(ABC):
    """
    Interfaz abstracta para observadores del portfolio (Observer Pattern)
    """
    
    @abstractmethod
    def update(self, event: PortfolioEvent) -> None:
        """
        Método llamado cuando ocurre un evento en el portfolio
        
        Args:
            event: Evento del portfolio
        """
        pass


class RiskManager(PortfolioObserver):
    """
    Gestor de riesgo que implementa el patrón Observer
    
    Monitorea eventos del portfolio y aplica reglas de gestión de riesgo.
    Demuestra:
    - Observer Pattern: Reacciona a eventos del portfolio
    - Single Responsibility: Solo gestiona riesgo
    - Strategy Pattern: Diferentes reglas de riesgo pueden implementarse
    """
    
    def __init__(self, max_risk_per_trade: float = 0.02, max_total_exposure: float = 0.10):
        """
        Constructor del gestor de riesgo
        
        Args:
            max_risk_per_trade: Riesgo máximo por operación (default: 2%)
            max_total_exposure: Exposición máxima total (default: 10%)
        """
        self._max_risk_per_trade = max_risk_per_trade
        self._max_total_exposure = max_total_exposure
        self._logger = logging.getLogger(__name__)
        self._risk_violations = []
    
    @property
    def max_risk_per_trade(self) -> float:
        """Riesgo máximo por operación"""
        return self._max_risk_per_trade
    
    @property
    def max_total_exposure(self) -> float:
        """Exposición máxima total"""
        return self._max_total_exposure
    
    @property
    def risk_violations(self) -> list:
        """Lista de violaciones de riesgo"""
        return self._risk_violations.copy()
    
    def update(self, event: PortfolioEvent) -> None:
        """
        Reaccionar a eventos del portfolio
        
        Args:
            event: Evento del portfolio
        """
        if event.event_type == "position_opened":
            self._check_position_risk(event.data)
        elif event.event_type == "capital_changed":
            self._check_capital_changes(event.data)
        elif event.event_type == "position_closed":
            self._analyze_closed_position(event.data)
    
    def _check_position_risk(self, position_data: Dict[str, Any]) -> None:
        """
        Verificar el riesgo de una nueva posición
        
        Args:
            position_data: Datos de la posición
        """
        risk_amount = position_data.get('risk_amount', 0)
        total_capital = position_data.get('total_capital', 1)
        
        risk_percentage = risk_amount / total_capital if total_capital > 0 else 0
        
        if risk_percentage > self._max_risk_per_trade:
            violation = {
                'timestamp': position_data.get('timestamp'),
                'type': 'position_risk_exceeded',
                'risk_percentage': risk_percentage,
                'max_allowed': self._max_risk_per_trade,
                'position_id': position_data.get('position_id')
            }
            self._risk_violations.append(violation)
            
            self._logger.warning(
                f"⚠️  Riesgo alto detectado en {position_data.get('position_id')}: "
                f"{risk_percentage:.2%} (máximo: {self._max_risk_per_trade:.2%})"
            )
    
    def _check_capital_changes(self, capital_data: Dict[str, Any]) -> None:
        """
        Verificar cambios en el capital
        
        Args:
            capital_data: Datos del cambio de capital
        """
        change_type = capital_data.get('type')
        change_amount = capital_data.get('change', 0)
        new_capital = capital_data.get('new_capital', 0)
        
        if change_type == 'withdrawal' and abs(change_amount) > new_capital * 0.5:
            self._logger.warning(
                f"⚠️  Retiro grande detectado: {abs(change_amount):,.2f} "
                f"({abs(change_amount)/new_capital:.1%} del capital)"
            )
    
    def _analyze_closed_position(self, position_data: Dict[str, Any]) -> None:
        """
        Analizar posición cerrada para aprendizaje
        
        Args:
            position_data: Datos de la posición cerrada
        """
        pnl = position_data.get('pnl', 0)
        
        if pnl < 0:  # Pérdida
            self._logger.info(f"📊 Posición cerrada con pérdida: ${pnl:,.2f}")
    
    def get_risk_summary(self) -> Dict[str, Any]:
        """
        Obtener resumen de riesgo
        
        Returns:
            Diccionario con estadísticas de riesgo
        """
        return {
            'max_risk_per_trade': self._max_risk_per_trade,
            'max_total_exposure': self._max_total_exposure,
            'total_violations': len(self._risk_violations),
            'recent_violations': len([v for v in self._risk_violations[-10:]]),
            'violation_types': list(set(v['type'] for v in self._risk_violations))
        }


class Portfolio:
    """
    Clase principal para gestión de portfolio
    
    Implementa múltiples patrones de diseño:
    - Observer: Para notificar cambios
    - Strategy: Para diferentes métodos de cálculo
    - Singleton: Para instancia única (opcional)
    """
    
    def __init__(self, initial_capital: float, name: str = "Default Portfolio"):
        """
        Constructor del portfolio
        
        Args:
            initial_capital: Capital inicial
            name: Nombre del portfolio
        """
        if initial_capital <= 0:
            raise ValueError("El capital inicial debe ser positivo")
        
        # Atributos privados (encapsulación)
        self._initial_capital = initial_capital
        self._current_capital = initial_capital
        self._name = name
        self._positions: Dict[str, Position] = {}
        self._closed_positions: List[Position] = []
        self._observers: List[PortfolioObserver] = []
        self._trade_history: List[Dict[str, Any]] = []
        
        # Thread safety
        self._lock = Lock()
        
        # Logger
        self._logger = logging.getLogger(__name__)
        
        self._logger.info(f"Portfolio '{name}' creado con capital inicial: ${initial_capital:,.2f}")
    
    # Propiedades (getters con encapsulación)
    @property
    def name(self) -> str:
        """Nombre del portfolio"""
        return self._name
    
    @property
    def initial_capital(self) -> float:
        """Capital inicial"""
        return self._initial_capital
    
    @property
    def current_capital(self) -> float:
        """Capital actual"""
        return self._current_capital
    
    @property
    def open_positions(self) -> Dict[str, Position]:
        """Posiciones abiertas (copia para evitar modificaciones)"""
        return {k: v for k, v in self._positions.items() if v.is_open}
    
    @property
    def closed_positions(self) -> List[Position]:
        """Posiciones cerradas (copia)"""
        return self._closed_positions.copy()
    
    @property
    def total_positions(self) -> int:
        """Número total de posiciones abiertas"""
        return len(self.open_positions)
    
    @property
    def total_pnl(self) -> float:
        """P&L total del portfolio"""
        return self._current_capital - self._initial_capital
    
    @property
    def total_return(self) -> float:
        """Retorno total como porcentaje"""
        return (self._current_capital - self._initial_capital) / self._initial_capital
    
    # Observer Pattern
    def add_observer(self, observer: PortfolioObserver) -> None:
        """
        Añadir observador al portfolio
        
        Args:
            observer: Observador a añadir
        """
        if observer not in self._observers:
            self._observers.append(observer)
            self._logger.info(f"Observador añadido: {observer.__class__.__name__}")
    
    def remove_observer(self, observer: PortfolioObserver) -> None:
        """
        Remover observador del portfolio
        
        Args:
            observer: Observador a remover
        """
        if observer in self._observers:
            self._observers.remove(observer)
            self._logger.info(f"Observador removido: {observer.__class__.__name__}")
    
    def _notify_observers(self, event: PortfolioEvent) -> None:
        """
        Notificar a todos los observadores
        
        Args:
            event: Evento a notificar
        """
        for observer in self._observers:
            try:
                observer.update(event)
            except Exception as e:
                self._logger.error(f"Error notificando observador {observer.__class__.__name__}: {e}")
    
    # Gestión de capital
    def deposit(self, amount: float, description: str = "Depósito") -> None:
        """
        Depositar capital al portfolio
        
        Args:
            amount: Cantidad a depositar
            description: Descripción del depósito
        """
        if amount <= 0:
            raise ValueError("El depósito debe ser positivo")
        
        with self._lock:
            self._current_capital += amount
            
            # Registrar transacción
            self._trade_history.append({
                "timestamp": datetime.now(timezone.utc),
                "type": "deposit",
                "amount": amount,
                "description": description,
                "capital_after": self._current_capital
            })
            
            self._logger.info(f"💰 Depósito: ${amount:,.2f} - {description}")
            
            # Notificar observadores
            event = PortfolioEvent("capital_changed", {
                "old_capital": self._current_capital - amount,
                "new_capital": self._current_capital,
                "change": amount,
                "type": "deposit"
            })
            self._notify_observers(event)
    
    def withdraw(self, amount: float, description: str = "Retiro") -> bool:
        """
        Retirar capital del portfolio
        
        Args:
            amount: Cantidad a retirar
            description: Descripción del retiro
            
        Returns:
            True si el retiro fue exitoso, False si no hay fondos suficientes
        """
        if amount <= 0:
            raise ValueError("El retiro debe ser positivo")
        
        with self._lock:
            if amount > self._current_capital:
                self._logger.warning(f"❌ Fondos insuficientes para retiro de ${amount:,.2f}")
                return False
            
            old_capital = self._current_capital
            self._current_capital -= amount
            
            # Registrar transacción
            self._trade_history.append({
                "timestamp": datetime.now(timezone.utc),
                "type": "withdrawal",
                "amount": amount,
                "description": description,
                "capital_after": self._current_capital
            })
            
            self._logger.info(f"💸 Retiro: ${amount:,.2f} - {description}")
            
            # Notificar observadores
            event = PortfolioEvent("capital_changed", {
                "old_capital": old_capital,
                "new_capital": self._current_capital,
                "change": -amount,
                "type": "withdrawal"
            })
            self._notify_observers(event)
            
            return True
    
    # Gestión de posiciones
    def open_position(self, symbol: str, position_type: str, size: float, 
                     entry_price: float, stop_loss: Optional[float] = None,
                     take_profit: Optional[float] = None,
                     metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Abrir una nueva posición
        
        Args:
            symbol: Símbolo del instrumento
            position_type: Tipo de posición ("LONG" o "SHORT")
            size: Tamaño de la posición
            entry_price: Precio de entrada
            stop_loss: Stop loss (opcional)
            take_profit: Take profit (opcional)
            metadata: Metadatos adicionales
            
        Returns:
            ID de la posición creada
        """
        # Validar tipo de posición
        if position_type.upper() not in ["LONG", "SHORT"]:
            raise ValueError("El tipo de posición debe ser 'LONG' o 'SHORT'")
        
        pos_type = PositionType.LONG if position_type.upper() == "LONG" else PositionType.SHORT
        
        # Crear posición
        position = Position(
            symbol=symbol,
            position_type=pos_type,
            size=size,
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            metadata=metadata or {}
        )
        
        # Generar ID único
        position_id = f"{symbol}_{position.entry_time.strftime('%Y%m%d_%H%M%S_%f')}"
        
        with self._lock:
            self._positions[position_id] = position
            
            self._logger.info(
                f"📈 Posición abierta: {position_id} - {position_type} {size} {symbol} @ {entry_price}"
            )
            
            # Notificar observadores
            event = PortfolioEvent("position_opened", {
                "position_id": position_id,
                "symbol": symbol,
                "type": position_type,
                "size": size,
                "entry_price": entry_price,
                "risk_amount": abs(entry_price - (stop_loss or entry_price)) * size,
                "total_capital": self._current_capital
            })
            self._notify_observers(event)
        
        return position_id
    
    def close_position(self, position_id: str, exit_price: float, 
                      partial_size: Optional[float] = None) -> float:
        """
        Cerrar una posición
        
        Args:
            position_id: ID de la posición
            exit_price: Precio de salida
            partial_size: Tamaño parcial a cerrar (opcional)
            
        Returns:
            P&L de la posición cerrada
        """
        if position_id not in self._positions:
            raise ValueError(f"Posición no encontrada: {position_id}")
        
        with self._lock:
            position = self._positions[position_id]
            
            if not position.is_open:
                raise ValueError(f"La posición {position_id} ya está cerrada")
            
            # Cerrar posición completa o parcial
            if partial_size is None or partial_size >= position.size:
                # Cerrar completamente
                pnl = position.close_position(exit_price)
                self._closed_positions.append(position)
                del self._positions[position_id]
                
                self._logger.info(
                    f"📉 Posición cerrada: {position_id} - P&L: ${pnl:,.2f}"
                )
            else:
                # Cerrar parcialmente (implementación simplificada)
                # En una implementación real, se crearían dos posiciones
                raise NotImplementedError("Cierre parcial no implementado aún")
            
            # Actualizar capital
            self._current_capital += pnl
            
            # Notificar observadores
            event = PortfolioEvent("position_closed", {
                "position_id": position_id,
                "pnl": pnl,
                "exit_price": exit_price,
                "new_capital": self._current_capital
            })
            self._notify_observers(event)
            
            return pnl
    
    def get_position(self, position_id: str) -> Optional[Position]:
        """
        Obtener una posición específica
        
        Args:
            position_id: ID de la posición
            
        Returns:
            Posición o None si no existe
        """
        return self._positions.get(position_id)
    
    def calculate_unrealized_pnl(self, current_prices: Dict[str, float]) -> float:
        """
        Calcular P&L no realizado
        
        Args:
            current_prices: Precios actuales por símbolo
            
        Returns:
            P&L no realizado total
        """
        total_unrealized = 0.0
        
        for position in self._positions.values():
            if position.is_open and position.symbol in current_prices:
                current_price = current_prices[position.symbol]
                unrealized_pnl = position.calculate_pnl(current_price)
                total_unrealized += unrealized_pnl
        
        return total_unrealized
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """
        Obtener resumen del portfolio
        
        Returns:
            Diccionario con estadísticas del portfolio
        """
        open_positions = self.open_positions
        closed_positions = self.closed_positions
        
        return {
            "name": self.name,
            "initial_capital": self.initial_capital,
            "current_capital": self.current_capital,
            "total_pnl": self.total_pnl,
            "total_return": self.total_return,
            "open_positions": len(open_positions),
            "closed_positions": len(closed_positions),
            "total_trades": len(closed_positions),
            "symbols_traded": list(set(pos.symbol for pos in open_positions.values())),
            "creation_time": getattr(self, '_creation_time', datetime.now(timezone.utc))
        }
    
    def reset(self) -> None:
        """
        Resetear el portfolio a su estado inicial
        """
        with self._lock:
            self._current_capital = self._initial_capital
            self._positions.clear()
            self._closed_positions.clear()
            self._trade_history.clear()
            
            self._logger.info(f"Portfolio '{self.name}' reseteado")
            
            # Notificar observadores
            event = PortfolioEvent("portfolio_reset", {
                "capital": self._initial_capital
            })
            self._notify_observers(event)
    
    def __str__(self) -> str:
        """Representación string del portfolio"""
        return (f"Portfolio(name='{self.name}', capital=${self.current_capital:,.2f}, "
                f"positions={self.total_positions})")
    
    def __repr__(self) -> str:
        """Representación detallada del portfolio"""
        return (f"Portfolio(name='{self.name}', initial_capital=${self.initial_capital:,.2f}, "
                f"current_capital=${self.current_capital:,.2f}, "
                f"open_positions={len(self.open_positions)}, "
                f"closed_positions={len(self.closed_positions)})")
