import Sidebar from './Sidebar';
import TopNavBar from './TopNavBar';

export default function Layout({ children, activePage, setActivePage }) {
  return (
    <div className="flex h-screen bg-dark-900 overflow-hidden">
      <Sidebar activePage={activePage} setActivePage={setActivePage} />
      <div className="flex flex-col flex-1 overflow-hidden">
        <TopNavBar activePage={activePage} />
        <main className="flex-1 overflow-y-auto p-4 md:p-6 bg-grid-pattern">
          {children}
        </main>
      </div>
    </div>
  );
}
